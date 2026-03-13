'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import Navigation from '@/components/Navigation';
import ProtectedLayout from '@/components/ProtectedLayout';
import { opportunitiesApi } from '@/lib/api';
import { OpportunitiesFeedData, JobPost, JobApplication } from '@/types';
import { 
  Plus, Briefcase, MapPin, Clock, Filter, CheckCircle2, 
  Building2, ExternalLink, Edit2, Trash2
} from 'lucide-react';

export default function OpportunitiesPage() {
  return (
    <ProtectedLayout>
      <OpportunitiesFeed />
    </ProtectedLayout>
  );
}

function OpportunitiesFeed() {
  const [data, setData] = useState<OpportunitiesFeedData | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'all' | 'my-posts' | 'my-applications'>('all');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await opportunitiesApi.getFeed();
        setData(response.data);
      } catch (error) {
        console.error('Failed to fetch opportunities:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-brand-blue"></div>
      </div>
    );
  }

  const getDisplayJobs = () => {
    if (!data) return [];
    switch (activeTab) {
      case 'my-posts':
        return data.my_jobs;
      case 'my-applications':
        return []; // Show applications separately
      default:
        return data.jobs;
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 pb-safe">
      <Navigation />

      <main className="relative z-10 pt-[calc(env(safe-area-inset-top,0px)+1.5rem)] md:pt-32 px-4 sm:px-6 md:px-8 max-w-[76rem] mx-auto min-h-[100dvh] w-full animate-fade-in-up">
        
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
          <div>
            <h1 className="text-2xl md:text-3xl font-heading font-bold text-slate-900 mb-2">Opportunities</h1>
            <p className="text-slate-500">Discover and post job opportunities in the community</p>
          </div>
          <Link href="/opportunities/create" className="btn-soft-blue">
            <Plus className="w-4 h-4" /> Post Opportunity
          </Link>
        </div>

        {/* Tabs */}
        <div className="flex items-center gap-2 mb-8 border-b border-slate-200">
          {[
            { id: 'all', label: 'All Opportunities', count: data?.jobs.length },
            { id: 'my-posts', label: 'My Posts', count: data?.my_jobs.length },
            { id: 'my-applications', label: 'My Applications', count: data?.my_applications.length },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                activeTab === tab.id
                  ? 'border-brand-blue text-brand-blue'
                  : 'border-transparent text-slate-600 hover:text-slate-900'
              }`}
            >
              {tab.label}
              {tab.count !== undefined && (
                <span className="ml-2 px-2 py-0.5 bg-slate-100 text-slate-600 rounded-full text-xs">
                  {tab.count}
                </span>
              )}
            </button>
          ))}
        </div>

        {/* Content */}
        {activeTab === 'my-applications' ? (
          <ApplicationsList applications={data?.my_applications || []} />
        ) : (
          <JobsGrid jobs={getDisplayJobs()} isMyPosts={activeTab === 'my-posts'} />
        )}
      </main>
    </div>
  );
}

function JobsGrid({ jobs, isMyPosts }: { jobs: JobPost[], isMyPosts: boolean }) {
  if (jobs.length === 0) {
    return (
      <div className="empty-state min-h-[400px]">
        <Briefcase className="w-8 h-8 text-slate-400 mb-4" />
        <h3 className="text-lg font-heading font-bold text-slate-900 mb-2">No opportunities found</h3>
        <p className="text-slate-500">Check back later for new opportunities</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
      {jobs.map((job) => (
        <JobCard key={job.id} job={job} isMyPosts={isMyPosts} />
      ))}
    </div>
  );
}

function JobCard({ job, isMyPosts }: { job: JobPost, isMyPosts: boolean }) {
  return (
    <div className="structural-card interactive p-6 group/card">
      <div className="flex items-start justify-between gap-4 mb-5">
        <div>
          <span className="text-[10px] font-extrabold text-slate-400 uppercase tracking-widest block mb-1.5">
            {job.job_type}
          </span>
          <h3 className="font-extrabold text-slate-900 text-[16px] leading-snug group-hover/card:text-brand-blue transition-colors">
            {job.title}
          </h3>
        </div>
        <div className="shrink-0">
          {job.status === 'ACTIVE' ? (
            <span className="badge-active flex items-center gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5" /> Active
            </span>
          ) : (
            <span className="badge-pending flex items-center gap-1.5">
              <Clock className="w-3.5 h-3.5" /> {job.status}
            </span>
          )}
        </div>
      </div>

      <div className="flex items-center gap-4 mb-4 text-sm text-slate-500">
        <span className="flex items-center gap-1">
          <Building2 className="w-4 h-4" /> {job.location_type}
        </span>
        {job.location && (
          <span className="flex items-center gap-1">
            <MapPin className="w-4 h-4" /> {job.location}
          </span>
        )}
      </div>

      <div className="bg-slate-50 border border-slate-100 rounded-2xl p-4 mb-6">
        <div className="flex items-center gap-3">
          {job.posted_by_avatar ? (
            <img src={job.posted_by_avatar} alt={job.posted_by_name} className="w-10 h-10 rounded-xl object-cover" />
          ) : (
            <div className="w-10 h-10 rounded-xl bg-blue-50 text-brand-blue flex items-center justify-center font-bold">
              {job.posted_by_name.charAt(0).toUpperCase()}
            </div>
          )}
          <div>
            <p className="text-[13px] font-bold text-slate-900">{job.posted_by_name}</p>
            <p className="text-[11px] text-slate-500">{job.applications_count} applicants</p>
          </div>
        </div>
      </div>

      <div className="flex items-center justify-between pt-4 border-t border-slate-100 mt-auto">
        <span className="text-[12px] font-bold text-slate-400">
          Posted {new Date(job.created_at).toLocaleDateString()}
        </span>
        <div className="flex items-center gap-2">
          {isMyPosts ? (
            <>
              <Link href={`/opportunities/${job.slug}/edit`} className="btn-ghost hover:bg-blue-50 hover:text-brand-blue">
                <Edit2 className="w-4 h-4" />
              </Link>
              <Link href={`/opportunities/${job.slug}/applicants`} className="btn-soft-blue text-xs px-3 py-2">
                Review
              </Link>
            </>
          ) : (
            <Link href={`/opportunities/${job.slug}`} className="btn-soft-blue">
              View <ExternalLink className="w-3.5 h-3.5" />
            </Link>
          )}
        </div>
      </div>
    </div>
  );
}

function ApplicationsList({ applications }: { applications: JobApplication[] }) {
  if (applications.length === 0) {
    return (
      <div className="empty-state min-h-[400px]">
        <Briefcase className="w-8 h-8 text-slate-400 mb-4" />
        <h3 className="text-lg font-heading font-bold text-slate-900 mb-2">No applications yet</h3>
        <p className="text-slate-500">Start applying to opportunities that match your skills</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {applications.map((app) => (
        <div key={app.id} className="structural-card p-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-blue-50 text-brand-blue flex items-center justify-center font-bold text-lg">
              {app.applicant_avatar ? (
                <img src={app.applicant_avatar} alt={app.applicant_name} className="w-full h-full rounded-xl object-cover" />
              ) : (
                app.applicant_name.charAt(0).toUpperCase()
              )}
            </div>
            <div>
              <h4 className="font-bold text-slate-900">{app.job_title}</h4>
              <p className="text-sm text-slate-500">Applied on {new Date(app.created_at).toLocaleDateString()}</p>
            </div>
          </div>
          <span className={`badge-${app.status.toLowerCase()}`}>{app.status}</span>
        </div>
      ))}
    </div>
  );
}
