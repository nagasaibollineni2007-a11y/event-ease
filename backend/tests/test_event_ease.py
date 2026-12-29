def _login(client, email, password):
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    return resp.get_json()["access_token"]


def test_customer_registration_and_otp_flow(client):
    reg = client.post(
        "/api/auth/register/customer",
        json={
            "full_name": "Priya Verma",
            "email": "priya@test.local",
            "mobile": "9876543211",
            "password": "Password123",
            "confirm_password": "Password123",
            "state": "Telangana",
            "city": "Hyderabad",
            "pincode": "500033",
            "accepted_terms": True,
        },
    )
    assert reg.status_code == 201
    data = reg.get_json()
    dev_otp = data["otp_info"]["dev_otp"]

    # Login before verification must fail
    pre_login = client.post("/api/auth/login", json={"email": "priya@test.local", "password": "Password123"})
    assert pre_login.status_code == 403

    # Verify with wrong OTP fails
    bad_ver = client.post("/api/auth/verify-otp", json={"email": "priya@test.local", "otp": "000000"})
    assert bad_ver.status_code == 400

    # Verify with correct OTP activates account
    ok_ver = client.post("/api/auth/verify-otp", json={"email": "priya@test.local", "otp": dev_otp})
    assert ok_ver.status_code == 200

    token = _login(client, "priya@test.local", "Password123")
    assert token


def test_rbac_prevents_cross_role_access(client, seed_core):
    cust_token = _login(client, "customer@test.local", "CustPass123")
    vend_token = _login(client, "vendor@test.local", "VendPass123")

    # Customer cannot access vendor or admin endpoints
    r1 = client.get("/api/vendor/overview", headers={"Authorization": f"Bearer {cust_token}"})
    assert r1.status_code == 403
    r2 = client.get("/api/admin/overview", headers={"Authorization": f"Bearer {cust_token}"})
    assert r2.status_code == 403

    # Vendor cannot access admin or customer endpoints
    r3 = client.get("/api/admin/overview", headers={"Authorization": f"Bearer {vend_token}"})
    assert r3.status_code == 403
    r4 = client.get("/api/customer/overview", headers={"Authorization": f"Bearer {vend_token}"})
    assert r4.status_code == 403


def test_unapproved_vendor_cannot_publish_and_admin_can_approve(client, seed_core):
    reg = client.post(
        "/api/auth/register/vendor",
        json={
            "business_name": "New Decor",
            "owner_name": "Suresh",
            "email": "newvendor@test.local",
            "mobile": "9888888888",
            "password": "Password123",
            "confirm_password": "Password123",
            "business_category": "Decoration",
            "business_description": "Floral decor",
            "business_address": "10 Road",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001",
            "service_locations": "Hyderabad",
        },
    )
    assert reg.status_code == 201
    otp = reg.get_json()["otp_info"]["dev_otp"]
    ver = client.post("/api/auth/verify-otp", json={"email": "newvendor@test.local", "otp": otp})
    assert ver.status_code == 200
    assert ver.get_json()["vendor_status"] == "PENDING_APPROVAL"

    vend_token = _login(client, "newvendor@test.local", "Password123")
    pub_attempt = client.post(
        "/api/vendor/services",
        headers={"Authorization": f"Bearer {vend_token}"},
        json={
            "name": "Stage Setup",
            "description": "Stage",
            "category_id": seed_core["service_category"].id,
            "starting_price": 5000,
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001",
            "coverage_area": "Hyderabad",
        },
    )
    assert pub_attempt.status_code == 403

    # Admin approves vendor
    admin_token = _login(client, "admin@test.local", "AdminPass123")
    vendors_resp = client.get("/api/admin/vendors?status=PENDING_APPROVAL", headers={"Authorization": f"Bearer {admin_token}"})
    vid = vendors_resp.get_json()["vendors"][0]["id"]
    app_resp = client.post(f"/api/admin/vendors/{vid}/approve", headers={"Authorization": f"Bearer {admin_token}"})
    assert app_resp.status_code == 200

    # Now vendor can publish
    pub_ok = client.post(
        "/api/vendor/services",
        headers={"Authorization": f"Bearer {vend_token}"},
        json={
            "name": "Stage Setup",
            "description": "Stage",
            "category_id": seed_core["service_category"].id,
            "starting_price": 5000,
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001",
            "coverage_area": "Hyderabad",
        },
    )
    assert pub_ok.status_code == 201


def test_booking_inventory_overbooking_and_double_booking_protection(client, seed_core):
    cust_token = _login(client, "customer@test.local", "CustPass123")
    vend_token = _login(client, "vendor@test.local", "VendPass123")
    vendor_id = seed_core["vendor"].id
    product_id = seed_core["product"].id
    service_id = seed_core["service"].id

    # Book 7 out of 10 chairs (INSTANT)
    b1 = client.post(
        "/api/customer/bookings",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={
            "vendor_id": vendor_id,
            "event_type": "Birthday",
            "event_date": "2027-05-10",
            "rental_start_date": "2027-05-10",
            "rental_end_date": "2027-05-11",
            "event_location": "Hyderabad",
            "booking_method": "INSTANT",
            "items": [{"item_type": "RENTAL", "product_id": product_id, "quantity": 7}],
        },
    )
    assert b1.status_code == 201
    assert b1.get_json()["booking"]["status"] == "CONFIRMED"

    # Attempting to book 5 more chairs (total 12 > 10) must fail with 409
    b2 = client.post(
        "/api/customer/bookings",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={
            "vendor_id": vendor_id,
            "event_type": "Birthday",
            "event_date": "2027-05-10",
            "rental_start_date": "2027-05-10",
            "rental_end_date": "2027-05-11",
            "event_location": "Hyderabad",
            "booking_method": "INSTANT",
            "items": [{"item_type": "RENTAL", "product_id": product_id, "quantity": 5}],
        },
    )
    assert b2.status_code == 409

    # Instant service booking on date 2027-06-15
    s1 = client.post(
        "/api/customer/bookings",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={
            "vendor_id": vendor_id,
            "event_type": "Marriage",
            "event_date": "2027-06-15",
            "event_location": "Hyderabad",
            "booking_method": "INSTANT",
            "items": [{"item_type": "SERVICE", "service_id": service_id, "quantity": 1}],
        },
    )
    assert s1.status_code == 201
    booking_id = s1.get_json()["booking"]["id"]

    # Second booking for same vendor on same confirmed date must be rejected (409)
    s2 = client.post(
        "/api/customer/bookings",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={
            "vendor_id": vendor_id,
            "event_type": "Reception",
            "event_date": "2027-06-15",
            "event_location": "Hyderabad",
            "booking_method": "INSTANT",
            "items": [{"item_type": "SERVICE", "service_id": service_id, "quantity": 1}],
        },
    )
    assert s2.status_code == 409

    # Review before completion fails; after completion succeeds once
    rev_early = client.post(
        "/api/customer/reviews",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={"booking_id": booking_id, "rating": 5, "comment": "Great!"},
    )
    assert rev_early.status_code == 400

    comp = client.post(
        f"/api/vendor/bookings/{booking_id}/complete",
        headers={"Authorization": f"Bearer {vend_token}"},
    )
    assert comp.status_code == 200

    rev_ok = client.post(
        "/api/customer/reviews",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={"booking_id": booking_id, "rating": 5, "comment": "Amazing service!"},
    )
    assert rev_ok.status_code == 201

    rev_dup = client.post(
        "/api/customer/reviews",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={"booking_id": booking_id, "rating": 4, "comment": "Duplicate"},
    )
    assert rev_dup.status_code == 409


def test_vendor_can_edit_items_save_booking_and_query_ai(client, seed_core):
    vend_token = _login(client, "vendor@test.local", "VendPass123")
    cust_token = _login(client, "customer@test.local", "CustPass123")
    service_id = seed_core["service"].id
    product_id = seed_core["product"].id
    vendor_id = seed_core["vendor"].id

    # Vendor edits service price and title
    svc_upd = client.put(
        f"/api/vendor/services/{service_id}",
        headers={"Authorization": f"Bearer {vend_token}"},
        json={"name": "Updated Catering", "starting_price": 15000},
    )
    assert svc_upd.status_code == 200
    assert svc_upd.get_json()["service"]["starting_price"] == 15000

    # Vendor edits rental product prices & stock
    prod_upd = client.put(
        f"/api/vendor/products/{product_id}",
        headers={"Authorization": f"Bearer {vend_token}"},
        json={"rental_price": 75, "delivery_charge": 250, "total_quantity": 20},
    )
    assert prod_upd.status_code == 200
    assert prod_upd.get_json()["product"]["rental_price"] == 75
    assert prod_upd.get_json()["product"]["total_quantity"] == 20

    # Customer creates booking, vendor updates & saves booking details
    b = client.post(
        "/api/customer/bookings",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={
            "vendor_id": vendor_id,
            "event_type": "Birthday",
            "event_date": "2027-07-20",
            "event_location": "Old Hall",
            "booking_method": "REQUEST",
            "items": [{"item_type": "SERVICE", "service_id": service_id, "quantity": 1}],
        },
    )
    assert b.status_code == 201
    bid = b.get_json()["booking"]["id"]

    b_save = client.put(
        f"/api/vendor/bookings/{bid}",
        headers={"Authorization": f"Bearer {vend_token}"},
        json={
            "event_location": "Grand Convention Hall",
            "guest_count": 200,
            "subtotal": 18000,
            "delivery_charge": 500,
            "special_instructions": "Stage setup at 4 PM",
        },
    )
    assert b_save.status_code == 200
    assert b_save.get_json()["booking"]["total_amount"] == 18500
    assert b_save.get_json()["booking"]["event_location"] == "Grand Convention Hall"

    # AI query assistant works (rule-based fallback when GEMINI_API_KEY is unset)
    ai_resp = client.post("/api/ai/query", json={"query": "Updated Catering"})
    assert ai_resp.status_code == 200
    ai_data = ai_resp.get_json()
    assert ai_data["mode"] == "RULE_BASED_FALLBACK"
    assert len(ai_data["suggestions"]["services"]) >= 1

    # Smart event planner, guest RSVP, and loyalty points
    ev_resp = client.post(
        "/api/customer/events",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={
            "name": "Ananya Wedding",
            "event_type": "Marriage",
            "event_date": "2027-08-15",
            "location": "Hyderabad",
            "guest_count": 250,
            "total_budget": 500000,
        },
    )
    assert ev_resp.status_code == 201
    ev_id = ev_resp.get_json()["event"]["id"]

    smart_resp = client.post(
        f"/api/customer/events/{ev_id}/smart-plan",
        headers={"Authorization": f"Bearer {cust_token}"},
    )
    assert smart_resp.status_code == 200
    assert len(smart_resp.get_json()["event"]["tasks"]) >= 5
    assert len(smart_resp.get_json()["budget_recommendations"]) == 5

    guest_resp = client.post(
        f"/api/customer/events/{ev_id}/guests",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={"name": "Rahul Sharma", "contact": "9999999999"},
    )
    assert guest_resp.status_code == 201
    guest_id = guest_resp.get_json()["guest"]["id"]

    rsvp_resp = client.patch(
        f"/api/customer/events/{ev_id}/guests/{guest_id}",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={"rsvp_status": "CONFIRMED"},
    )
    assert rsvp_resp.status_code == 200
    assert rsvp_resp.get_json()["guest"]["rsvp_status"] == "CONFIRMED"
