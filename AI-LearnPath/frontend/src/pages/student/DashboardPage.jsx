import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles, ClipboardCheck, Video, VideoOff
} from 'lucide-react';
import DynamicGreeting from '../../components/common/DynamicGreeting';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import { useAuth } from '../../hooks/useAuth';
import { dashboardService } from '../../services/dashboardService';

const DashboardPage = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [bgVideoEnabled, setBgVideoEnabled] = useState(() => {
    try {
      const saved = localStorage.getItem('dashboard_bg_video');
      return saved === null ? true : saved === 'true';
    } catch {
      return true;
    }
  });

  const toggleBgVideo = () => {
    setBgVideoEnabled(prev => {
      const next = !prev;
      try { localStorage.setItem('dashboard_bg_video', String(next)); } catch {}
      return next;
    });
  };

  useEffect(() => {
    dashboardService.getDashboard()
      .then(d => setData(d))
      .catch(() => setData(null))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-96">
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className="relative w-full min-h-[calc(100vh-7rem)] rounded-2xl overflow-hidden border border-slate-200/80 dark:border-zinc-800/80 shadow-md bg-slate-100 dark:bg-zinc-950">
      {/* Ambient Looping Student Studying Background Video */}
      {bgVideoEnabled && (
        <div className="absolute inset-0 z-0 pointer-events-none overflow-hidden">
          <video
            autoPlay
            loop
            muted
            playsInline
            preload="auto"
            className="w-full h-full object-cover object-center opacity-90 dark:opacity-80 transition-opacity duration-500"
          >
            <source src="/videos/student-studying.mp4" type="video/mp4" />
            <source src="https://assets.mixkit.co/videos/4519/4519-1080.mp4" type="video/mp4" />
          </video>
          <div className="absolute inset-0 bg-gradient-to-b from-white/55 via-transparent to-white/25 dark:from-zinc-950/65 dark:via-zinc-950/15 dark:to-zinc-950/55" />
        </div>
      )}

      <div className="relative z-10">
        {/* Header + Quick Actions (Attached flush to top) */}
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 px-5 sm:px-6 py-4 bg-white/80 dark:bg-zinc-900/75 backdrop-blur-md border-b border-white/50 dark:border-zinc-700/60 shadow-sm">
          <DynamicGreeting userName={user?.name || 'Student'} className="mb-0" />
          <div className="flex flex-wrap sm:flex-nowrap items-center gap-2.5 shrink-0">
            <button
              onClick={() => navigate('/assessments/diagnostic')}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs sm:text-sm font-bold shadow-sm transition-all cursor-pointer whitespace-nowrap"
            >
              <ClipboardCheck size={16} />
              <span>{data?.diagnostic_completed ? 'Retake Diagnostic' : 'Start Diagnostic'}</span>
            </button>
            <button
              onClick={() => navigate('/courses/ai-tutor')}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white/95 dark:bg-slate-800/95 border border-slate-200 dark:border-slate-700 hover:border-emerald-500 text-slate-800 dark:text-white text-xs sm:text-sm font-semibold shadow-sm transition-all cursor-pointer whitespace-nowrap"
            >
              <Sparkles size={16} className="text-emerald-500" />
              <span>AI Tutor</span>
            </button>
            <button
              onClick={toggleBgVideo}
              title={bgVideoEnabled ? 'Pause background study video' : 'Play background study video'}
              className="flex items-center gap-1.5 px-3 py-2.5 rounded-xl bg-white/95 dark:bg-slate-800/95 border border-slate-200 dark:border-slate-700 hover:border-emerald-500 text-slate-600 dark:text-slate-300 text-xs font-semibold shadow-sm transition-all cursor-pointer whitespace-nowrap"
            >
              {bgVideoEnabled ? <Video size={15} className="text-emerald-500" /> : <VideoOff size={15} className="text-slate-400" />}
              <span className="hidden sm:inline">{bgVideoEnabled ? 'Video On' : 'Video Off'}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
