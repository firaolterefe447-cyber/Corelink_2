'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, Layers, Users, Briefcase, UserCircle } from 'lucide-react';
import { useAuthStore } from '@/stores/authStore';

interface NavigationProps {
  role?: 'EXPERT' | 'VISIONARY' | 'FOUNDER';
}

export default function Navigation({ role }: NavigationProps) {
  const pathname = usePathname();
  const { user } = useAuthStore();
  
  const currentRole = role || user?.role;
  
  const navItems = [
    { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { href: '/workspace', label: 'My Workspace', icon: Layers },
    { href: '/network', label: 'Network', icon: Users },
    { href: '/opportunities', label: 'Opportunities', icon: Briefcase },
  ];
  
  const isActive = (href: string) => {
    if (href === '/workspace') {
      return pathname.includes('/workspace') || pathname.includes('/expert') || pathname.includes('/visionary') || pathname.includes('/founder');
    }
    return pathname.startsWith(href);
  };

  return (
    <>
      {/* Desktop Navigation - Floating Glass Pill */}
      <div className="hidden md:flex fixed top-6 left-0 right-0 z-[60] justify-center pointer-events-none px-4 transition-all duration-500 animate-fade-in-down">
        <div className="pointer-events-auto flex items-center p-1.5 pl-2 pr-2 bg-white/80 backdrop-blur-xl border border-slate-200/60 shadow-[0_8px_32px_rgba(0,0,0,0.06)] rounded-full gap-1">
          {navItems.map((item) => {
            const active = isActive(item.href);
            const Icon = item.icon;
            
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`px-5 py-2.5 rounded-full text-[13px] font-semibold transition-all flex items-center gap-2 ${
                  active
                    ? 'bg-brand-blue text-white shadow-md shadow-blue-600/20 hover:bg-brand-blue-dark'
                    : 'text-slate-600 hover:text-brand-blue hover:bg-blue-50/80'
                }`}
                aria-current={active ? 'page' : undefined}
              >
                <Icon className="w-4 h-4 opacity-70" />
                {item.label}
              </Link>
            );
          })}
          
          <Link
            href={`/u/${user?.id}`}
            target="_blank"
            rel="noopener noreferrer"
            className="px-5 py-2.5 rounded-full text-[13px] font-semibold text-slate-600 hover:text-brand-blue hover:bg-blue-50/80 transition-all flex items-center gap-2 group"
          >
            <UserCircle className="w-4 h-4 opacity-70" />
            My Profile
          </Link>
        </div>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 z-[100] bg-white border-t border-slate-200 shadow-[0_-4px_20px_rgba(0,0,0,0.02)] flex justify-between w-full h-[60px]" style={{ paddingBottom: 'env(safe-area-inset-bottom, 0px)' }}>
        {navItems.map((item) => {
          const active = isActive(item.href);
          const Icon = item.icon;
          
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex-1 flex flex-col items-center justify-center py-1 transition-colors px-1 ${
                active ? 'text-brand-blue' : 'text-slate-500 hover:text-slate-900'
              }`}
            >
              <Icon className={`w-6 h-6 mb-0.5 ${active ? 'fill-blue-50 stroke-[2.5]' : 'stroke-[2]'}`} />
              <span className="text-[10px] font-medium tracking-tight whitespace-nowrap truncate w-full text-center">
                {item.label}
              </span>
            </Link>
          );
        })}
        
        <Link
          href={`/u/${user?.id}`}
          target="_blank"
          className="flex-1 flex flex-col items-center justify-center py-1 text-slate-500 hover:text-slate-900 transition-colors px-1"
        >
          {user?.avatar ? (
            <img 
              src={user.avatar} 
              alt="Profile" 
              className="w-6 h-6 mb-0.5 rounded-full object-cover border border-slate-200"
            />
          ) : (
            <UserCircle className="w-6 h-6 mb-0.5 stroke-[2]" />
          )}
          <span className="text-[10px] font-medium tracking-tight whitespace-nowrap truncate w-full text-center">
            My Profile
          </span>
        </Link>
      </nav>
    </>
  );
}
