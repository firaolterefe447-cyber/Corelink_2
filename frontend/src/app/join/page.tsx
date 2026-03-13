"use client";

import { useEffect } from "react";
import Link from "next/link";
import { GraduationCap, Briefcase, Building2, ArrowLeft, ArrowRight, ChevronRight } from "lucide-react";

export default function JoinGatePage() {
  useEffect(() => {
    document.title = "Join CoreLink - Select Your Profile";
  }, []);

  const roles = [
    {
      id: "visionary",
      title: "Student & Learner",
      description: "Studying, self-taught, or just starting your career journey.",
      icon: GraduationCap,
      href: "/register/visionary",
      buttonText: "Select Student",
    },
    {
      id: "expert",
      title: "Professional",
      description: "Working, freelancing, or applying established skills in the real world.",
      icon: Briefcase,
      href: "/register/expert",
      buttonText: "Select Professional",
    },
    {
      id: "founder",
      title: "Business / Company",
      description: "Founders, organizations, or businesses looking to connect, collaborate, and grow.",
      icon: Building2,
      href: "/register/founder",
      buttonText: "Select Business",
    },
  ];

  return (
    <div className="min-h-[100dvh] flex flex-col justify-center py-6 lg:py-12 px-4 sm:px-6 relative z-10 overflow-hidden bg-slate-50">
      <style jsx global>{`
        @keyframes fadeInUp {
          from { opacity: 0; transform: translateY(15px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .animate-fade-in-up {
          animation: fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) forwards;
          opacity: 0;
        }
        .delay-100 { animation-delay: 0.1s; }
        .delay-200 { animation-delay: 0.2s; }
        .delay-300 { animation-delay: 0.3s; }
        .delay-400 { animation-delay: 0.4s; }
        .delay-500 { animation-delay: 0.5s; }
        
        .hybrid-card {
          background: #FFFFFF;
          border: 1px solid rgba(226, 232, 240, 0.9);
          border-radius: 1rem;
          box-shadow: 0 2px 8px -2px rgba(15, 23, 42, 0.02);
          transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
          will-change: transform;
        }
        
        @media (min-width: 1024px) {
          .hybrid-card {
            border-radius: 1.5rem;
          }
        }
        
        .hybrid-card:hover {
          border-color: #0A66C2;
          box-shadow: 0 12px 20px -5px rgba(10, 102, 194, 0.08);
          transform: translateY(-2px);
        }
        
        .hybrid-card:active {
          transform: scale(0.98);
        }
        
        .btn-card-action {
          display: inline-flex;
          align-items: center;
          justify-content: space-between;
          border-radius: 9999px;
          font-weight: 700;
          background-color: #EFF6FF;
          color: #0A66C2;
          border: 1px solid #DBEAFE;
          min-height: 48px;
          padding: 0.5rem 1.5rem;
          font-size: 14.5px;
          transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
          width: 100%;
        }
        
        .hybrid-card:hover .btn-card-action {
          background-color: #0A66C2;
          color: #FFFFFF;
          border-color: #0A66C2;
        }
      `}</style>

      {/* Header Section */}
      <div className="max-w-xl lg:max-w-6xl mx-auto w-full mb-8 lg:mb-12 animate-fade-in-up delay-100">
        <Link
          href="/"
          className="inline-flex items-center gap-2 text-slate-500 hover:text-[#0A66C2] transition-colors font-bold text-[13px] uppercase tracking-wider focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2] rounded-full px-2 py-1 -ml-2 mb-6 lg:mb-8"
        >
          <ArrowLeft className="w-4 h-4" />
          Back
        </Link>

        <h1 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold text-slate-900 mb-2 lg:text-center" style={{ fontFamily: "'Plus Jakarta Sans', sans-serif", letterSpacing: "-0.02em" }}>
          Which best describes you?
        </h1>
        <p className="text-slate-500 mt-2 text-sm lg:text-base font-medium lg:text-center">
          Select a profile to customize your experience.
        </p>
      </div>

      {/* Selection Grid */}
      <main className="max-w-xl lg:max-w-6xl mx-auto w-full animate-fade-in-up delay-200">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-3 sm:gap-4 lg:gap-8">
          {roles.map((role, index) => {
            const Icon = role.icon;
            return (
              <Link
                key={role.id}
                href={role.href}
                className="hybrid-card p-4 lg:p-10 group focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2] block"
                style={{ animationDelay: `${0.3 + index * 0.1}s` }}
              >
                <div className="flex flex-row lg:flex-col items-center lg:items-start h-full">
                  <div className="w-12 h-12 lg:w-16 lg:h-16 rounded-full lg:rounded-2xl bg-[#EFF6FF] text-[#0A66C2] flex items-center justify-center flex-shrink-0 group-hover:bg-[#0A66C2] group-hover:text-white lg:group-hover:bg-[#EFF6FF] lg:group-hover:text-[#0A66C2] lg:group-hover:scale-110 transition-all duration-300 mr-4 lg:mr-0 lg:mb-6">
                    <Icon className="w-5 h-5 lg:w-8 lg:h-8" />
                  </div>

                  <div className="flex-grow pr-2 lg:pr-0 flex flex-col h-full text-left">
                    <h2 className="text-[16px] lg:text-xl font-bold lg:font-extrabold text-slate-900 mb-0.5 lg:mb-2">
                      {role.title}
                    </h2>
                    <p className="text-[13px] lg:text-[15px] text-slate-500 lg:text-slate-600 font-medium leading-tight lg:leading-relaxed flex-grow lg:mb-10">
                      {role.description}
                    </p>

                    <div className="hidden lg:block w-full mt-auto pt-4 border-t border-slate-100/80 group-hover:border-transparent transition-colors">
                      <div className="btn-card-action">
                        <span>{role.buttonText}</span>
                        <ArrowRight className="w-4 h-4 transition-transform duration-300 group-hover:translate-x-1" />
                      </div>
                    </div>
                  </div>

                  <div className="flex-shrink-0 text-slate-300 group-hover:text-[#0A66C2] transition-colors duration-300 block lg:hidden">
                    <ChevronRight className="w-5 h-5 transition-transform duration-300 group-hover:translate-x-1" />
                  </div>
                </div>
              </Link>
            );
          })}
        </div>

        {/* Help Link */}
        <div className="mt-8 lg:mt-14 text-center animate-fade-in-up delay-500">
          <p className="text-slate-500 text-[13px] lg:text-[14.5px] font-medium">
            Need help choosing?{" "}
            <a
              href="https://t.me/corelinkteam"
              target="_blank"
              rel="noopener noreferrer"
              className="text-[#0A66C2] font-extrabold hover:text-[#004182] hover:underline transition-colors ml-1 inline-flex items-center gap-1"
            >
              Contact Support
            </a>
          </p>
        </div>
      </main>
    </div>
  );
}
