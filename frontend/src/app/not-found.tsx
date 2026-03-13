import Link from 'next/link';
import { Home, Search } from 'lucide-react';

export default function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 px-4">
      <div className="w-full max-w-md text-center">
        <div className="w-20 h-20 bg-slate-100 rounded-full flex items-center justify-center mx-auto mb-6">
          <Search className="w-10 h-10 text-slate-400" />
        </div>
        <h1 className="text-6xl font-heading font-bold text-slate-200 mb-2">404</h1>
        <h2 className="text-2xl font-heading font-bold text-slate-900 mb-2">
          Page Not Found
        </h2>
        <p className="text-slate-500 mb-6">
          The page you&apos;re looking for doesn&apos;t exist or has been moved.
        </p>
        <div className="flex items-center justify-center gap-3">
          <Link href="/dashboard" className="btn-soft-blue flex items-center gap-2">
            <Home className="w-4 h-4" />
            Go to Dashboard
          </Link>
          <Link href="/network" className="btn-manage">
            Browse Network
          </Link>
        </div>
      </div>
    </div>
  );
}
