'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import { networkApi } from '@/lib/api';
import { SearchResult } from '@/types';
import { 
  ArrowLeft, MapPin, Briefcase, Award, Mail, 
  Linkedin, Github, Globe, Share2
} from 'lucide-react';

export default function PublicProfilePage() {
  const params = useParams();
  const username = params.username as string;
  
  const [profile, setProfile] = useState<SearchResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const response = await networkApi.getPublicProfile(username);
        setProfile(response.data);
      } catch (err: any) {
        setError('Profile not found or not public');
      } finally {
        setLoading(false);
      }
    };

    if (username) {
      fetchProfile();
    }
  }, [username]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-brand-blue"></div>
      </div>
    );
  }

  if (error || !profile) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 px-4">
        <div className="text-center">
          <h1 className="text-2xl font-heading font-bold text-slate-900 mb-2">Profile Not Found</h1>
          <p className="text-slate-500 mb-4">{error || 'This profile may not exist or is not public.'}</p>
          <Link href="/network" className="btn-soft-blue">
            Browse Network
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-50">
        <div className="max-w-[76rem] mx-auto px-4 sm:px-6 md:px-8 py-4 flex items-center justify-between">
          <Link href="/network" className="flex items-center gap-2 text-slate-600 hover:text-slate-900 transition-colors">
            <ArrowLeft className="w-5 h-5" />
            <span className="font-medium">Back to Network</span>
          </Link>
          <button 
            onClick={() => {
              navigator.clipboard.writeText(window.location.href);
              // Could show toast here
            }}
            className="btn-manage text-sm py-2 px-3"
          >
            <Share2 className="w-4 h-4" /> Share Profile
          </button>
        </div>
      </header>

      <main className="max-w-[76rem] mx-auto px-4 sm:px-6 md:px-8 py-8">
        {/* Profile Header */}
        <div className="bg-white rounded-2xl p-6 md:p-8 shadow-sm border border-slate-200 mb-6">
          <div className="flex flex-col md:flex-row items-start gap-6">
            {/* Avatar */}
            <div className="w-24 h-24 md:w-32 md:h-32 rounded-2xl bg-gradient-to-br from-brand-blue to-blue-600 flex items-center justify-center text-white font-bold text-4xl md:text-5xl shrink-0 overflow-hidden">
              {profile.avatar ? (
                <img src={profile.avatar} alt={profile.full_name} className="w-full h-full object-cover" />
              ) : (
                profile.full_name.charAt(0).toUpperCase()
              )}
            </div>

            {/* Info */}
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-2">
                <h1 className="text-2xl md:text-3xl font-heading font-bold text-slate-900">
                  {profile.full_name}
                </h1>
                {profile.is_verified && (
                  <span className="text-emerald-500" title="Verified Profile">
                    <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M6.267 3.455a3.066 3.066 0 001.745-.723 3.066 3.066 0 013.976 0 3.066 3.066 0 001.745.723 3.066 3.066 0 012.812 2.812c.051.643.304 1.254.723 1.745a3.066 3.066 0 010 3.976 3.066 3.066 0 00-.723 1.745 3.066 3.066 0 01-2.812 2.812 3.066 3.066 0 00-1.745.723 3.066 3.066 0 01-3.976 0 3.066 3.066 0 00-1.745-.723 3.066 3.066 0 01-2.812-2.812 3.066 3.066 0 00-.723-1.745 3.066 3.066 0 010-3.976 3.066 3.066 0 00.723-1.745 3.066 3.066 0 012.812-2.812zm7.44 5.252a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                  </span>
                )}
              </div>
              
              <p className="text-brand-blue font-semibold mb-3">{profile.role}</p>
              
              {profile.headline && (
                <p className="text-slate-600 mb-4 text-lg">{profile.headline}</p>
              )}

              <div className="flex flex-wrap items-center gap-4 text-sm text-slate-500">
                {profile.current_location && (
                  <span className="flex items-center gap-1">
                    <MapPin className="w-4 h-4" /> {profile.current_location}
                  </span>
                )}
                {profile.admin_rating && (
                  <span className="flex items-center gap-1 text-emerald-600">
                    <Award className="w-4 h-4" /> Rating: {profile.admin_rating}/5
                  </span>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Bio */}
            {profile.bio_narrative && (
              <div className="structural-card p-6">
                <h2 className="text-lg font-heading font-bold text-slate-900 mb-4">About</h2>
                <p className="text-slate-600 leading-relaxed">{profile.bio_narrative}</p>
              </div>
            )}

            {/* Skills */}
            {profile.skills && profile.skills.length > 0 && (
              <div className="structural-card p-6">
                <h2 className="text-lg font-heading font-bold text-slate-900 mb-4">Skills</h2>
                <div className="flex flex-wrap gap-2">
                  {profile.skills.map((skill, i) => (
                    <span 
                      key={i} 
                      className="px-3 py-1.5 bg-blue-50 text-brand-blue rounded-lg text-sm font-medium"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Field of Interest (for Visionaries) */}
            {profile.field_of_interest && (
              <div className="structural-card p-6">
                <h2 className="text-lg font-heading font-bold text-slate-900 mb-4">Field of Interest</h2>
                <p className="text-slate-600">{profile.field_of_interest}</p>
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Contact */}
            <div className="structural-card p-6">
              <h3 className="font-heading font-bold text-slate-900 mb-4">Contact</h3>
              <div className="space-y-3">
                <a 
                  href={`mailto:${profile.email}`}
                  className="flex items-center gap-3 text-slate-600 hover:text-brand-blue transition-colors"
                >
                  <Mail className="w-5 h-5" />
                  <span className="text-sm">Send Email</span>
                </a>
              </div>
            </div>

            {/* Social Links */}
            <div className="structural-card p-6">
              <h3 className="font-heading font-bold text-slate-900 mb-4">Connect</h3>
              <div className="flex items-center gap-3">
                <a href="#" className="w-10 h-10 rounded-lg bg-blue-50 text-brand-blue flex items-center justify-center hover:bg-brand-blue hover:text-white transition-colors">
                  <Linkedin className="w-5 h-5" />
                </a>
                <a href="#" className="w-10 h-10 rounded-lg bg-slate-100 text-slate-600 flex items-center justify-center hover:bg-slate-800 hover:text-white transition-colors">
                  <Github className="w-5 h-5" />
                </a>
                <a href="#" className="w-10 h-10 rounded-lg bg-blue-50 text-blue-500 flex items-center justify-center hover:bg-blue-500 hover:text-white transition-colors">
                  <Globe className="w-5 h-5" />
                </a>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
