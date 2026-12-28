export type UserRole = 'CUSTOMER' | 'VENDOR' | 'ADMIN';

export type VendorStatus =
  | 'EMAIL_VERIFICATION_PENDING'
  | 'PENDING_APPROVAL'
  | 'APPROVED'
  | 'REJECTED'
  | 'SUSPENDED';

export interface User {
  id: number;
  email: string;
  mobile: string;
  role: UserRole;
  is_email_verified: boolean;
  is_active: boolean;
  is_suspended: boolean;
  preferred_language: string;
  created_at?: string;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  icon?: string;
}

export interface ServicePackage {
  id: number;
  service_id: number;
  name: string;
  description?: string;
  price: number;
  features: string[];
}

export interface Service {
  id: number;
  vendor_id: number;
  vendor_name: string;
  vendor_verified: boolean;
  category_id: number;
  category_name: string;
  name: string;
  description: string;
  starting_price: number;
  pricing_type: string;
  city: string;
  state: string;
  pincode: string;
  coverage_area: string;
  event_types: string[];
  instant_booking: boolean;
  is_active: boolean;
  is_available: boolean;
  avg_rating: number;
  total_reviews: number;
  booking_count: number;
  images: { id: number; image_url: string; is_primary: boolean }[];
  terms_and_conditions?: string;
  packages?: ServicePackage[];
}

export interface RentalProduct {
  id: number;
  vendor_id: number;
  vendor_name: string;
  vendor_verified: boolean;
  category_id: number;
  category_name: string;
  name: string;
  description: string;
  rental_price: number;
  purchase_price: number | null;
  security_deposit: number;
  min_rental_days: number;
  max_rental_days: number;
  delivery_charge: number;
  pickup_available: boolean;
  damage_policy?: string;
  city: string;
  state: string;
  pincode: string;
  instant_booking: boolean;
  available_quantity: number;
  total_quantity: number;
  is_available: boolean;
  avg_rating: number;
  total_reviews: number;
  booking_count: number;
  images: { id: number; image_url: string; is_primary: boolean }[];
}

export interface VendorProfile {
  id: number;
  user_id: number;
  business_name: string;
  owner_name: string;
  business_category: string;
  business_description: string;
  business_address?: string;
  city: string;
  state: string;
  pincode: string;
  service_locations: string;
  status: VendorStatus;
  is_verified: boolean;
  instant_booking_enabled: boolean;
  avg_rating: number;
  total_reviews: number;
  rejection_reason?: string;
}

export interface Booking {
  id: number;
  booking_code: string;
  customer_id: number;
  customer_name?: string;
  vendor_id: number;
  vendor_name?: string;
  booking_type: string;
  event_type: string;
  event_date: string;
  rental_start_date?: string;
  rental_end_date?: string;
  event_location: string;
  guest_count: number;
  special_instructions?: string;
  booking_method: string;
  status: string;
  subtotal: number;
  delivery_charge: number;
  security_deposit: number;
  total_amount: number;
  paid_amount: number;
  items: {
    id: number;
    item_type: string;
    service_id?: number;
    product_id?: number;
    title: string;
    quantity: number;
    rental_days: number;
    unit_price: number;
    total_price: number;
  }[];
  history?: {
    id: number;
    from_status?: string;
    to_status: string;
    note?: string;
    created_at: string;
  }[];
  created_at?: string;
}
