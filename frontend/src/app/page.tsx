'use client';

import { useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import { ArrowRight, ArrowLeft, Globe } from 'lucide-react';

export default function HomePage() {
  const [langOpen, setLangOpen] = useState(false);
  const heroImgRef = useRef<HTMLImageElement>(null);

  useEffect(() => {
    document.title = "CoreLink Ethiopia - Innovation and Talent Hub";
    
    // Load fonts exactly like Django template
    const link1 = document.createElement('link');
    link1.rel = 'preconnect';
    link1.href = 'https://fonts.googleapis.com';
    document.head.appendChild(link1);
    
    const link2 = document.createElement('link');
    link2.rel = 'preconnect';
    link2.href = 'https://fonts.gstatic.com';
    link2.crossOrigin = 'anonymous';
    document.head.appendChild(link2);
    
    const link3 = document.createElement('link');
    link3.rel = 'stylesheet';
    link3.href = 'https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Plus+Jakarta+Sans:ital,wght@0,400;0,500;0,600;0,700;0,800;0,900;1,600;1,700&display=swap';
    document.head.appendChild(link3);

    // Load Alpine.js dependency
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js';
    script.defer = true;
    document.head.appendChild(script);

    // Intersection Observer for scroll reveals (exact Django logic)
    const observerOptions = { root: null, rootMargin: '0px', threshold: 0.1 };
    const observer = new IntersectionObserver((entries, observer) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const target = entry.target as HTMLElement;
          target.style.willChange = 'transform, opacity';
          requestAnimationFrame(() => {
            target.classList.add('is-visible');
          });
          setTimeout(() => {
            target.style.willChange = 'auto';
          }, 1200);
          observer.unobserve(entry.target);
        }
      });
    }, observerOptions);

    document.querySelectorAll('.scroll-fade-up').forEach((el) => {
      observer.observe(el);
    });

    // PC Spotlight Physics (exact Django logic)
    if(window.innerWidth >= 1024) {
      document.querySelectorAll('.spotlight-card').forEach(card => {
        card.addEventListener('mousemove', (e: Event) => {
          const mouseEvent = e as MouseEvent;
          const rect = card.getBoundingClientRect();
          const x = mouseEvent.clientX - rect.left;
          const y = mouseEvent.clientY - rect.top;
          (card as HTMLElement).style.setProperty('--mouse-x', `${x}px`);
          (card as HTMLElement).style.setProperty('--mouse-y', `${y}px`);
        });
      });
    }

    // Fluid Hardware Parallax for Hero (exact Django logic)
    let ticking = false;
    const heroImg = heroImgRef.current;

    window.addEventListener('scroll', () => {
      if (!ticking && heroImg) {
        window.requestAnimationFrame(() => {
          const scrolled = window.scrollY;
          if(scrolled < window.innerHeight) {
            heroImg.style.transform = `translate3d(0, ${scrolled * 0.3}px, 0) scale(1.05)`;
          }
          ticking = false;
        });
        ticking = true;
      }
    }, { passive: true });

    return () => {
      window.removeEventListener('scroll', () => {});
      observer.disconnect();
    };
  }, []);

  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <>
      <style jsx global>{`
        :root {
          --font-heading: 'Plus Jakarta Sans', sans-serif;
          --font-body: 'Inter', sans-serif;
          --bg-void: #020617;
          --text-luminous: #f8fafc;
          --ease-fluid: cubic-bezier(0.16, 1, 0.3, 1);
          --ease-spring: cubic-bezier(0.175, 0.885, 0.32, 1.1);
        }

        html {
          scroll-behavior: smooth;
          -webkit-tap-highlight-color: transparent;
        }

        body {
          font-family: var(--font-body);
          background-color: var(--bg-void);
          color: var(--text-luminous);
          overflow-x: hidden;
          -webkit-font-smoothing: antialiased;
          -moz-osx-font-smoothing: grayscale;
          margin: 0;
          padding: 0;
        }

        h1, h2, h3, h4, h5, h6, .font-heading {
          font-family: var(--font-heading);
        }

        /* === GPU-ACCELERATED ANIMATIONS === */
        .reveal-mask { overflow: hidden; position: relative; }
        .reveal-text {
          animation: revealUp 1.2s var(--ease-fluid) forwards;
          transform: translate3d(0, 110%, 0) rotate(2deg);
          opacity: 0; transform-origin: left bottom;
          will-change: transform, opacity;
        }

        @keyframes revealUp {
          0% { transform: translate3d(0, 110%, 0) rotate(2deg); opacity: 0; filter: blur(8px); }
          100% { transform: translate3d(0, 0, 0) rotate(0); opacity: 1; filter: blur(0); }
        }

        .delay-100 { animation-delay: 100ms; }
        .delay-200 { animation-delay: 200ms; }
        .delay-300 { animation-delay: 300ms; }

        @keyframes breathe {
          0% { transform: scale(1.0) translateZ(0); }
          100% { transform: scale(1.06) translateZ(0); }
        }
        .bg-breathe {
          animation: breathe 35s ease-in-out infinite alternate;
          will-change: transform;
        }

        /* === CINEMATIC SCROLL REVEAL === */
        .scroll-fade-up {
          opacity: 0;
          transform: translate3d(0, 40px, 0) scale(0.98);
          transition: opacity 1s var(--ease-fluid), transform 1s var(--ease-fluid);
          will-change: opacity, transform;
        }
        .scroll-fade-up.is-visible {
          opacity: 1;
          transform: translate3d(0, 0, 0) scale(1);
        }

        /* === MOUSE SPOTLIGHT (PC MAGIC UX) === */
        .spotlight-card { position: relative; isolation: isolate; }
        .spotlight-card::before {
          content: ""; position: absolute; inset: -1px; border-radius: inherit;
          background: radial-gradient(600px circle at var(--mouse-x) var(--mouse-y), rgba(255,255,255,0.4), transparent 40%);
          z-index: -1; opacity: 0; transition: opacity 0.5s;
        }
        .spotlight-card:hover::before { opacity: 1; }
        .spotlight-content { background: inherit; border-radius: inherit; height: 100%; width: 100%; z-index: 1; }

        .text-balance { text-wrap: balance; }
        .text-pretty { text-wrap: pretty; }

        @keyframes drop-in {
          0% { transform: translateY(-100px) scale(0.8); opacity: 0; }
          100% { transform: translateY(0) scale(1); opacity: 1; }
        }
      `}</style>

      {/* I. MOBILE NAVIGATION - EXACT Django Template */}
      <nav className="lg:hidden fixed top-0 left-0 right-0 z-[100] bg-white/85 backdrop-blur-2xl border-b border-white/20 shadow-sm transition-all duration-300">
        <div className="px-5 h-16 w-full flex justify-between items-center">
          <div className="relative z-50">
            <button 
              onClick={() => setLangOpen(!langOpen)}
              aria-label="Toggle Language" 
              className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-100/80 border border-slate-200/80 rounded-full text-[13px] font-semibold text-slate-700 active:scale-95 transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2]"
            >
              <Globe className="w-4 h-4 text-slate-500" />
              <span>English</span>
              <ArrowLeft className={`w-4 h-4 text-slate-400 ml-0.5 transition-transform duration-300 ${langOpen ? 'rotate-180' : ''}`} />
            </button>
            {langOpen && (
              <div className="absolute top-full left-0 mt-3 w-48 bg-white/95 backdrop-blur-xl rounded-2xl shadow-[0_15px_30px_-5px_rgba(0,0,0,0.1)] border border-slate-100 overflow-hidden p-1.5">
                <button className="w-full text-left px-4 py-3 rounded-xl text-[13px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2] bg-slate-100 text-[#0A66C2] font-semibold">
                  English
                </button>
                <button className="w-full text-left px-4 py-3 rounded-xl text-[13px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2] text-slate-600 active:bg-slate-50">
                  አማርኛ
                </button>
              </div>
            )}
          </div>
          <div className="flex items-center gap-3">
            <Link href="/login" className="flex items-center justify-center min-h-[44px] px-2 text-[12px] font-extrabold text-slate-500 hover:text-slate-900 uppercase tracking-widest active:scale-95 transition-all focus-visible:outline-none focus-visible:underline">
              Log In
            </Link>
            <Link href="/join" className="bg-slate-900 text-white px-5 py-3 rounded-full text-[11px] font-extrabold uppercase tracking-[0.2em] shadow-md hover:shadow-lg active:scale-95 transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-slate-900">
              Join
            </Link>
          </div>
        </div>
      </nav>

      {/* I. PC NAVIGATION (Floating Glass Pill) - EXACT Django Template */}
      <nav className="hidden lg:flex fixed top-8 left-0 right-0 z-[100] justify-center px-4 pointer-events-none">
        <div className="pointer-events-auto relative group" style={{ animation: 'drop-in 1.2s var(--ease-spring) forwards' }}>
          <div className="absolute inset-0 bg-white/10 blur-2xl rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-700"></div>
          <div className="relative flex items-center gap-3 p-1.5 pl-3 bg-white/80 backdrop-blur-3xl border border-white/50 shadow-[0_10px_40px_-10px_rgba(0,0,0,0.15)] rounded-full transition-all duration-500 hover:shadow-[0_20px_50px_-10px_rgba(0,0,0,0.2)]">
            <div className="relative">
              <button 
                onClick={() => setLangOpen(!langOpen)}
                aria-label="Language Selector" 
                className="flex items-center gap-1.5 px-3.5 py-2 rounded-full bg-slate-100/50 hover:bg-slate-200/80 border border-slate-200/50 text-[13px] font-semibold text-slate-700 transition-all duration-300 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2]"
              >
                <Globe className="w-4 h-4 text-slate-400" />
                <span>English</span>
                <ArrowLeft className={`w-4 h-4 text-slate-400 transition-transform duration-500 ml-0.5 ${langOpen ? 'rotate-180' : ''}`} />
              </button>
              {langOpen && (
                <div className="absolute top-full left-0 mt-3 w-52 bg-white/95 backdrop-blur-2xl rounded-2xl shadow-[0_20px_40px_-10px_rgba(0,0,0,0.15)] border border-slate-100/80 p-1.5">
                  <button className="w-full text-left px-4 py-2.5 rounded-[12px] text-[13px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2] bg-slate-100 text-[#0A66C2] font-semibold">
                    English
                  </button>
                  <button className="w-full text-left px-4 py-2.5 rounded-[12px] text-[13px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2] text-slate-600 hover:bg-slate-50 hover:text-slate-900">
                    አማርኛ
                  </button>
                </div>
              )}
            </div>
            <div className="w-px h-6 bg-slate-200 mx-1"></div>
            <Link href="/login" className="px-3 py-2.5 text-[12px] font-extrabold uppercase tracking-[0.2em] text-slate-500 hover:text-slate-900 transition-colors focus-visible:outline-none focus-visible:underline">
              Log In
            </Link>
            <Link href="/join" className="relative overflow-hidden px-8 py-3.5 ml-1 rounded-full bg-slate-950 text-white shadow-md hover:shadow-xl hover:-translate-y-0.5 transition-all duration-300 active:scale-95 group focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-slate-900">
              <div className="absolute inset-0 bg-white/20 translate-y-full group-hover:translate-y-0 transition-transform duration-500 var(--ease-fluid) rounded-full"></div>
              <span className="relative z-10 text-[12px] font-extrabold uppercase tracking-[0.2em]">Join CoreLink</span>
            </Link>
          </div>
        </div>
      </nav>

      {/* II. HERO - EXACT Django Template */}
      <header className="relative w-full h-[100dvh] min-h-[650px] bg-slate-950 overflow-hidden flex flex-col justify-end selection:bg-[#0A66C2] selection:text-white">
        <div className="absolute inset-0 z-0">
          <div 
            ref={heroImgRef}
            className="w-full h-full bg-cover bg-center bg-breathe opacity-[0.40] scale-105"
            style={{ backgroundImage: 'url(/img/hero_image.jpg)' }}
          ></div>
          <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/40 to-slate-950/10"></div>
        </div>
        <div className="relative z-10 w-full max-w-[1600px] mx-auto px-6 md:px-12 pb-24 md:pb-36">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-end">
            <div className="lg:col-span-8">
              <div className="reveal-mask pb-2">
                <h1 className="font-heading reveal-text text-white font-black tracking-[-0.04em] leading-[0.85] text-[clamp(4rem,12vw,10.5rem)]">
                  CORELINK
                </h1>
              </div>
              <div className="reveal-mask">
                <h1 className="font-heading reveal-text delay-100 text-slate-400 font-black tracking-[-0.04em] leading-[0.85] text-[clamp(4rem,12vw,10.5rem)]">
                  ETHIOPIA
                </h1>
              </div>
            </div>
            <div className="lg:col-span-4 lg:mb-6 lg:pl-10">
              <div className="reveal-mask mb-10 md:mb-14">
                <p className="reveal-text delay-200 text-[1.1rem] md:text-[1.35rem] text-slate-300 font-normal leading-[1.6] text-balance">
                  Innovation and Talent Hub. Uniting Ethiopia's talent with opportunity.
                </p>
              </div>
              <div className="reveal-mask">
                <div className="reveal-text delay-300 w-full lg:w-auto">
                  <Link href="/join" className="group flex lg:inline-flex items-center gap-5 text-white hover:text-slate-200 transition-colors w-full lg:w-auto bg-white/5 lg:bg-transparent p-2.5 lg:p-0 rounded-full border border-white/10 lg:border-none active:scale-[0.98] lg:active:scale-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/50 focus-visible:ring-offset-8 focus-visible:ring-offset-slate-950">
                    <div className="h-14 w-14 lg:h-16 lg:w-16 rounded-full bg-white text-slate-950 flex shrink-0 items-center justify-center transition-transform duration-500 lg:group-hover:scale-110 shadow-lg">
                      <ArrowRight className="w-[22px] h-[22px] lg:group-hover:translate-x-1 transition-transform duration-500" />
                    </div>
                    <span className="text-[12px] lg:text-[13px] font-extrabold tracking-[0.2em] uppercase pr-4 lg:pr-0">
                      Start Your Journey
                    </span>
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* III. THE CONTENT PILLAR - EXACT Django Template */}
      <main className="py-24 md:py-36 relative z-20 rounded-t-[2.5rem] md:rounded-t-[3rem] -mt-12 shadow-[0_-24px_50px_rgba(0,0,0,0.25)] overflow-hidden bg-white">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[600px] bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-blue-50/70 via-white to-transparent opacity-100 pointer-events-none"></div>
        <div className="w-full px-6 md:px-12 max-w-[900px] mx-auto relative z-10 selection:bg-[#0A66C2] selection:text-white">
          <article className="flex flex-col gap-10 md:gap-14">
            <div className="relative scroll-fade-up">
              <div className="absolute -top-10 -left-4 md:-top-16 md:-left-12 font-heading font-black text-8xl md:text-9xl select-none -z-10 bg-clip-text text-transparent bg-gradient-to-b from-slate-200 to-transparent opacity-70" aria-hidden="true">
                "
              </div>
              <p className="font-heading text-[1.2rem] md:text-[1.5rem] lg:text-[1.65rem] text-slate-800 font-medium leading-[1.7] md:leading-[1.6] tracking-tight relative">
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#0A66C2] to-[#3b82f6] font-bold">CoreLink Community</span>
                {" "}is created to unite Ethiopian professionals, students, and business owners into a single, vibrant family. We are a space for innovation, fueling the startup and business world in Ethiopia by creating real opportunities for our country's emerging talent and connecting them to the right places to grow. By allowing younger students and emerging talent to join us, we create a space for them to grow within our community while securing their future professional journey by helping them build their profiles. This is a place where students, professionals, and business owners meet like-minded people and find the exact partners they need for their professional success. Our deepest goal is to spark the Ethiopian startup world and turn hidden dreams into a reality we can all share.
              </p>
            </div>
            <div className="relative flex items-center justify-center py-6 my-2 scroll-fade-up delay-100 group cursor-default">
              <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none z-0">
                <div className="w-48 h-48 bg-[#0A66C2]/5 blur-3xl rounded-full"></div>
              </div>
              <div className="h-[1.5px] flex-grow max-w-[140px] bg-gradient-to-r from-transparent via-slate-200 to-[#0A66C2]/40 z-10"></div>
              <div className="mx-5 md:mx-6 relative flex items-center justify-center z-10">
                <div className="absolute inset-0 bg-[#0A66C2]/20 blur-md rounded-xl rotate-45 transition-transform duration-700 ease-out group-hover:scale-125"></div>
                <div className="relative w-11 h-11 flex items-center justify-center bg-white border border-slate-100/80 shadow-[0_4px_16px_rgba(10,102,194,0.12)] rounded-xl rotate-45 transition-all duration-700 ease-[cubic-bezier(0.16,1,0.3,1)] group-hover:rotate-[225deg] group-hover:shadow-[0_8px_24px_rgba(10,102,194,0.2)] group-hover:border-[#0A66C2]/20">
                  <div className="-rotate-45 text-[#0A66C2] transition-transform duration-700 ease-[cubic-bezier(0.16,1,0.3,1)] group-hover:-rotate-[225deg]">
                    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>
                      <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>
                    </svg>
                  </div>
                </div>
              </div>
              <div className="h-[1.5px] flex-grow max-w-[140px] bg-gradient-to-l from-transparent via-slate-200 to-[#0A66C2]/40 z-10"></div>
            </div>
            <div className="scroll-fade-up delay-200 w-full">
              <div className="bg-gradient-to-br from-[#F8FAFC] to-white border border-slate-100 shadow-[0_10px_40px_-10px_rgba(0,0,0,0.05)] rounded-[2rem] p-8 md:p-12">
                <p className="text-[1.1rem] md:text-[1.25rem] text-slate-600 font-medium leading-[2] text-pretty">
                  Our members get a dedicated space to grow, whether it's through meeting like-minded people, finding a{" "}
                  <span className="font-bold text-slate-900 border-b-2 border-blue-200/70">co-founder for a business</span>,
                  {" "}or reaching for{" "}
                  <span className="font-bold text-slate-900 border-b-2 border-blue-200/70">better job opportunities</span>
                  {" "}and long-term career stability. For business owners, we offer a doorway into our community's talent pool, making it easy to find the right skills and professionals you need for your business to succeed. We allow everyone to create their own portfolio, giving you a place to showcase your work and secure your professional journey.
                </p>
                <div className="mt-8 pt-8 border-t border-slate-200/60 flex justify-center">
                  <p className="font-heading text-[1.35rem] md:text-[1.6rem] text-slate-800 font-extrabold tracking-tight text-center">
                    We bring every Ethiopian talent to{" "}
                    <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#0A66C2] to-[#3b82f6]">one Table</span>
                  </p>
                </div>
              </div>
            </div>
          </article>
        </div>
      </main>

      {/* IV. BESPOKE FOOTER - EXACT Django Template */}
      <footer className="bg-slate-950 text-white pt-24 pb-16 md:pt-32 md:pb-24 overflow-hidden relative z-10 selection:bg-slate-700 selection:text-white">
        <div className="w-full px-6 md:px-12 max-w-[1600px] mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-12 gap-12 md:gap-8">
            <div className="md:col-span-4 flex flex-col justify-between h-full scroll-fade-up delay-100 order-last md:order-first mt-12 md:mt-0">
              <div>
                <span className="font-heading block text-[32px] md:text-[40px] font-black tracking-tight text-white mb-2 md:mb-4 leading-none">CoreLink</span>
                <span className="text-slate-500 text-[11px] md:text-[12px] font-bold tracking-[0.2em] uppercase">© 2026 CoreLink Ethiopia</span>
              </div>
            </div>
            <div className="md:col-span-3 scroll-fade-up delay-100">
              <span className="block text-slate-500 font-extrabold text-[10px] md:text-[11px] uppercase tracking-[0.2em] mb-4 md:mb-6">Location</span>
              <p className="text-slate-200 text-[15px] md:text-[16px] leading-relaxed font-medium">Addis Ababa, Ethiopia</p>
            </div>
            <div className="md:col-span-3 scroll-fade-up delay-200">
              <span className="block text-slate-500 font-extrabold text-[10px] md:text-[11px] uppercase tracking-[0.2em] mb-4 md:mb-6">Contact</span>
              <div className="flex flex-col gap-4">
                <a href="mailto:corelinkethiopia@gmail.com" className="text-slate-200 text-[15px] md:text-[16px] font-medium hover:text-white transition-colors focus-visible:outline-none focus-visible:underline">
                  corelinkethiopia@gmail.com
                </a>
                <div className="flex items-center gap-3 text-slate-400 text-[13px] md:text-[14px]">
                  <span>Support Team</span>
                  <span className="w-1.5 h-1.5 rounded-full bg-slate-700"></span>
                  <a href="https://t.me/corelinkteam" target="_blank" rel="noopener noreferrer" className="hover:text-white transition-colors font-semibold focus-visible:outline-none focus-visible:underline">
                    @corelinkteam
                  </a>
                </div>
              </div>
            </div>
            <div className="md:col-span-2 flex flex-col justify-start scroll-fade-up delay-300">
              <span className="block text-slate-500 font-extrabold text-[10px] md:text-[11px] uppercase tracking-[0.2em] mb-4 md:mb-6">Community</span>
              <a href="https://t.me/CoreLinkEthiopia" target="_blank" rel="noopener noreferrer" className="spotlight-card group block p-px rounded-[1.5rem] bg-white/10 hover:bg-white/20 transition-colors duration-500 active:scale-[0.98] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white">
                <div className="spotlight-content bg-slate-950 flex flex-col items-start gap-4 p-5 md:p-6 rounded-[calc(1.5rem-1px)]">
                  <div className="flex items-center justify-between w-full">
                    <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className="text-[#3b82f6] group-hover:scale-110 group-hover:text-[#60a5fa] transition-all duration-500">
                      <path d="m22 2-7 20-4-9-9-4Z"/>
                      <path d="M22 2 11 13"/>
                    </svg>
                    <div className="w-8 h-8 rounded-full bg-white/5 flex items-center justify-center group-hover:bg-[#3b82f6] transition-colors duration-500">
                      <ArrowRight className="w-[14px] h-[14px] text-white group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform duration-500" />
                    </div>
                  </div>
                  <div>
                    <span className="block text-[14px] font-bold text-white">Join Telegram Community Group</span>
                  </div>
                </div>
              </a>
              <button 
                onClick={scrollToTop}
                aria-label="Scroll to top" 
                className="hidden md:flex items-center justify-center w-12 h-12 ml-auto mt-12 border border-white/20 rounded-full hover:bg-white hover:text-slate-950 hover:scale-110 transition-all duration-500 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white"
              >
                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <path d="m18 15-6-6-6-6 6"/>
                </svg>
              </button>
            </div>
          </div>
        </div>
      </footer>
    </>
  );
}
