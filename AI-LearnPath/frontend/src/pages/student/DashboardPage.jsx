import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Map, CheckCircle, BarChart2, Clock, ChevronRight,
  TrendingUp, Award, Play, Sparkles, ClipboardCheck
} from 'lucide-react';
import DynamicGreeting from '../../components/common/DynamicGreeting';
import StatCard from '../../components/common/StatCard';
import EmptyState from '../../components/common/EmptyState';
import ActivityFeed from '../../components/dashboard/ActivityFeed';
import GoalCard from '../../components/dashboard/GoalCard';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import { useAuth } from '../../hooks/useAuth';
import { dashboardService } from '../../services/dashboardService';

const DashboardPage = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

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

  const progress = data?.overall_progress || 0;
  const completedTopics = data?.completed_topics || 0;
  const skillScore = data?.diagnostic_completed ? `${Math.round(data?.skill_score || 0)}%` : 'Not Assessed';
  const studyHours = data?.study_hours_this_week ? `${data.study_hours_this_week.toFixed(1)}h` : '0h';
  const topItems = (data?.learning_path_items || []).slice(0, 5);
  const activities = data?.recent_activity || [];
  const rawCareer = user?.career || data?.career || '';
  const career = (!rawCareer || rawCareer.toLowerCase().includes('data scientist') || rawCareer.toLowerCase().includes('developer'))
    ? 'NEET (UG) 2026 Aspirant'
    : rawCareer;
  const readiness = Math.round(data?.career_readiness || 0);

  return (
    <div className="max-w-7xl mx-auto pb-12 space-y-6">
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
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 hover:border-emerald-500 text-slate-800 dark:text-white text-xs sm:text-sm font-semibold shadow-sm transition-all cursor-pointer"
          >
            <Sparkles size={16} className="text-emerald-500" />
            <span>AI Tutor</span>
          </button>
        </div>
      </div>

      {/* Key Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard
          title="Diagnostic & Quiz Score"
          value={skillScore}
          subtitle={data?.diagnostic_completed ? 'From assessments & quizzes' : 'Take diagnostic to calibrate'}
          icon={ClipboardCheck}
          color="purple"
        />
        <StatCard
          title="Overall Progress"
          value={`${Math.round(progress)}%`}
          subtitle="Across quizzes & path"
          icon={BarChart2}
          color="blue"
        />
        <StatCard
          title="Topics Completed"
          value={String(completedTopics)}
          subtitle="Milestones mastered"
          icon={CheckCircle}
          color="green"
        />
        <StatCard
          title="Study This Week"
          value={studyHours}
          subtitle="Logged study time"
          icon={Clock}
          color="orange"
        />
      </div>

      {/* Main Structured 2-Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column (2/3): Learning Path & Recent Activity */}
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white dark:bg-slate-800/80 p-6 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700/70">
            <div className="flex items-center justify-between mb-5">
              <div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <Map size={20} className="text-blue-600 dark:text-blue-400" />
                  <span>Your Learning Path</span>
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                  Personalized NEET study milestones generated from your diagnostic &amp; quizzes
                </p>
              </div>
              {topItems.length > 0 && (
                <button
                  onClick={() => navigate('/learning-path')}
                  className="text-xs sm:text-sm font-bold text-blue-600 dark:text-blue-400 hover:underline flex items-center gap-1 cursor-pointer"
                >
                  View All <ChevronRight size={14} />
                </button>
              )}
            </div>

            {topItems.length === 0 ? (
              <EmptyState
                icon={Map}
                title="No learning path yet"
                message="Complete the Diagnostic Assessment to generate your personalized NEET study sequence."
                actionLabel="Start Diagnostic"
                onAction={() => navigate('/assessments/diagnostic')}
              />
            ) : (
              <div className="space-y-3">
                {topItems.map((item, i) => (
                  <div
                    key={item.id || i}
                    onClick={() => navigate('/learning-path')}
                    className={`flex items-center gap-4 p-4 rounded-xl border transition-all cursor-pointer hover:shadow-sm ${
                      item.status === 'completed'
                        ? 'bg-emerald-50/70 dark:bg-emerald-950/20 border-emerald-200/60 dark:border-emerald-800/40'
                        : item.status === 'in_progress' || item.status === 'unlocked'
                        ? 'bg-blue-50/70 dark:bg-blue-950/20 border-blue-200/60 dark:border-blue-800/40'
                        : 'bg-slate-50 dark:bg-slate-900/50 border-slate-200/60 dark:border-slate-700/50'
                    }`}
                  >
                    <span
                      className={`w-8 h-8 rounded-xl flex items-center justify-center text-xs font-bold flex-shrink-0 ${
                        item.status === 'completed'
                          ? 'bg-emerald-500 text-white'
                          : item.status === 'in_progress' || item.status === 'unlocked'
                          ? 'bg-blue-600 text-white'
                          : 'bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-200'
                      }`}
                    >
                      {item.status === 'completed' ? '✓' : i + 1}
                    </span>
                    <div className="flex-1 min-w-0">
                      <p className="font-semibold text-slate-900 dark:text-white text-sm truncate">{item.title}</p>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400 capitalize mt-0.5">
                        {item.status === 'unlocked' ? 'Ready to start' : item.status?.replace('_', ' ') || 'Pending'}
                      </p>
                    </div>
                    <span className="text-xs text-blue-600 dark:text-blue-400 font-bold flex-shrink-0">
                      Open →
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {activities.length > 0 && (
            <div className="bg-white dark:bg-slate-800/80 p-6 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700/70">
              <h3 className="text-base font-bold text-slate-900 dark:text-white mb-4">Recent Activity</h3>
              <ActivityFeed activities={activities} />
            </div>
          )}
        </div>

        {/* Right Column (1/3): Readiness, Quizzes & Goal */}
        <div className="space-y-6">
          {/* Exam Readiness */}
          <div className="bg-white dark:bg-slate-800/80 p-6 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700/70">
            <h3 className="text-base font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
              <TrendingUp size={18} className="text-blue-600 dark:text-blue-400" />
              <span>Exam Readiness</span>
            </h3>
            <div className="flex flex-col items-center py-2">
              <div className="relative w-28 h-28 mb-3">
                <svg viewBox="0 0 100 100" className="w-full h-full -rotate-90">
                  <circle
                    cx="50"
                    cy="50"
                    r="40"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="10"
                    className="text-slate-100 dark:text-slate-700"
                  />
                  <circle
                    cx="50"
                    cy="50"
                    r="40"
                    fill="none"
                    stroke={readiness >= 70 ? '#22c55e' : readiness >= 40 ? '#f59e0b' : '#3b82f6'}
                    strokeWidth="10"
                    strokeDasharray={`${2 * Math.PI * 40}`}
                    strokeDashoffset={`${2 * Math.PI * 40 * (1 - readiness / 100)}`}
                    strokeLinecap="round"
                  />
                </svg>
                <span className="absolute inset-0 flex items-center justify-center text-2xl font-black text-slate-900 dark:text-white">
                  {readiness}%
                </span>
              </div>
              <p className="text-xs font-semibold text-slate-600 dark:text-slate-300 text-center mb-2">
                {readiness === 0
                  ? 'Complete a diagnostic or quiz to measure readiness'
                  : readiness >= 70
                  ? 'Strong NEET Exam Readiness'
                  : readiness >= 40
                  ? 'Building Momentum'
                  : 'Keep Practicing Quizzes'}
              </p>
              <button
                onClick={() => navigate('/career-readiness')}
                className="text-xs font-bold text-blue-600 dark:text-blue-400 hover:underline cursor-pointer"
              >
                View Readiness Breakdown →
              </button>
            </div>
          </div>

          {/* Quizzes & PYQ Papers */}
          <div className="bg-gradient-to-br from-zinc-900 to-zinc-950 p-5 rounded-2xl border border-emerald-500/30 shadow-sm space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-500/30 flex items-center gap-1">
                <Award size={11} /> Practice &amp; Tests
              </span>
              <span className="text-[11px] font-bold text-zinc-400">NEET UG</span>
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">Quizzes &amp; Previous Year Papers</h4>
              <p className="text-xs text-zinc-400 mt-1 leading-relaxed">
                Practice subject quizzes, diagnostic tests, and full 720-mark NTA papers with instant explanations.
              </p>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <button
                onClick={() => navigate('/courses/quiz')}
                className="flex items-center justify-center gap-1.5 py-2 px-3 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-bold transition-all cursor-pointer"
              >
                <Play size={12} className="fill-white" />
                <span>Unit Quizzes</span>
              </button>
              <button
                onClick={() => navigate('/pyq-papers')}
                className="flex items-center justify-center gap-1.5 py-2 px-3 bg-zinc-800 hover:bg-zinc-700 text-zinc-100 rounded-xl text-xs font-bold border border-zinc-700 transition-all cursor-pointer"
              >
                <span>PYQ Papers</span>
              </button>
            </div>
          </div>

          {career && (
            <GoalCard
              career={career}
              readiness={readiness}
              diagnostic_completed={data?.diagnostic_completed}
            />
          )}
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
