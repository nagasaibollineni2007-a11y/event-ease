import React, { useState } from 'react';
import { Upload, X } from 'lucide-react';
import api from '../services/api';

interface Props {
  folder: 'services' | 'products';
  imageUrls: string[];
  onChange: (urls: string[]) => void;
}

export const ImageUploader: React.FC<Props> = ({ folder, imageUrls, onChange }) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');

  const handleFiles = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;
    setError('');
    setUploading(true);
    try {
      const uploaded: string[] = [];
      for (const file of Array.from(files)) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('folder', folder);
        const res = await api.post('/auth/upload', formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
        if (res.data?.url) uploaded.push(res.data.url);
      }
      onChange([...imageUrls, ...uploaded]);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Image upload failed (max 5MB, PNG/JPG/WEBP).');
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center gap-3">
        <label className="btn-secondary cursor-pointer text-xs">
          <Upload className="h-3.5 w-3.5" />
          <span>{uploading ? 'Uploading...' : 'Upload Photos'}</span>
          <input
            type="file"
            accept="image/png,image/jpeg,image/webp"
            multiple
            onChange={handleFiles}
            className="hidden"
          />
        </label>
        <span className="text-xs text-slate-400">PNG, JPG, WEBP up to 5MB each</span>
      </div>
      {error && <p className="text-xs text-rose-600">{error}</p>}
      {imageUrls.length > 0 && (
        <div className="flex flex-wrap gap-2 pt-1">
          {imageUrls.map((url, idx) => (
            <div key={`${url}-${idx}`} className="relative h-16 w-16 overflow-hidden rounded-lg border border-slate-200">
              <img src={url} alt="Listing" className="h-full w-full object-cover" />
              <button
                type="button"
                onClick={() => onChange(imageUrls.filter((_, i) => i !== idx))}
                className="absolute right-0.5 top-0.5 rounded-full bg-slate-900/75 p-0.5 text-white hover:bg-rose-600"
                aria-label="Remove image"
              >
                <X className="h-3 w-3" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
