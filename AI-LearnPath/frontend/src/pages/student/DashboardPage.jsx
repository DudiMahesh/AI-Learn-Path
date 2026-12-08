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
    <div className="relative min-h-screen">
      {/* Ambient Looping Student Studying Background Video */}
      {bgVideoEnabled && (
        <div className="fixed inset-0 z-0 pointer-events-none overflow-hidden">
          <video
            autoPlay
            loop
            muted
            playsInline
            poster="https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=1600&auto=format&fit=crop&q=80"
            className="w-full h-full object-cover opacity-30 dark:opacity-25 scale-105"
          >
            <source src="https://assets.mixkit.co/videos/preview/mixkit-student-studying-at-a-desk-with-a-laptop-42592-large.mp4" type="video/mp4" />
            <source src="https://assets.mixkit.co/videos/preview/mixkit-young-woman-studying-at-home-42589-large.mp4" type="video/mp4" />
          </video>
          <div className="absolute inset-0 bg-gradient-to-b from-slate-50/80 via-slate-50/75 to-slate-100/90 dark:from-zinc-950/80 dark:via-zinc-950/75 dark:to-zinc-950/92 backdrop-blur-[1px]" />
        </div>
      )}

      <div className="relative z-10 max-w-7xl mx-auto pb-12 space-y-6">
        {/* Header + Quick Actions */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <DynamicGreeting userName={user?.name || 'Student'} />
          <div className="flex flex-wrap items-center gap-2.5">
            <button
              onClick={() => navigate('/assessments/diagnostic')}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs sm:text-sm font-bold shadow-sm transition-all cursor-pointer"
            >
              <ClipboardCheck size={16} />
              <span>{data?.diagnostic_completed ? 'Retake Diagnostic' : 'Start Diagnostic'}</span>
            </button>
            <button
              onClick={() => navigate('/courses/ai-tutor')}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white/90 dark:bg-slate-800/90 border border-slate-200 dark:border-slate-700 hover:border-emerald-500 text-slate-800 dark:text-white text-xs sm:text-sm font-semibold shadow-sm transition-all cursor-pointer"
            >
              <Sparkles size={16} className="text-emerald-500" />
              <span>AI Tutor</span>
            </button>
            <button
              onClick={toggleBgVideo}
              title={bgVideoEnabled ? 'Pause background study video' : 'Play background study video'}
              className="flex items-center gap-1.5 px-3 py-2.5 rounded-xl bg-white/90 dark:bg-slate-800/90 border border-slate-200 dark:border-slate-700 hover:border-emerald-500 text-slate-600 dark:text-slate-300 text-xs font-semibold shadow-sm transition-all cursor-pointer"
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
