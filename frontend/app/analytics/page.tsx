"use client";

import { 
  AreaChart, Area, 
  BarChart, Bar, 
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from "recharts";
import { TrendingUp, Users, Eye, MousePointerClick } from "lucide-react";

const engagementData = [
  { name: "Mon", linkedin: 4000, instagram: 2400, facebook: 2400 },
  { name: "Tue", linkedin: 3000, instagram: 1398, facebook: 2210 },
  { name: "Wed", linkedin: 2000, instagram: 9800, facebook: 2290 },
  { name: "Thu", linkedin: 2780, instagram: 3908, facebook: 2000 },
  { name: "Fri", linkedin: 1890, instagram: 4800, facebook: 2181 },
  { name: "Sat", linkedin: 2390, instagram: 3800, facebook: 2500 },
  { name: "Sun", linkedin: 3490, instagram: 4300, facebook: 2100 },
];

const conversionData = [
  { name: "Week 1", views: 4000, clicks: 2400 },
  { name: "Week 2", views: 5000, clicks: 3200 },
  { name: "Week 3", views: 7000, clicks: 4800 },
  { name: "Week 4", views: 9000, clicks: 6500 },
];

export default function AnalyticsView() {
  return (
    <div className="flex-1 space-y-8">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Analytics Dashboard</h2>
        <p className="text-muted-foreground">
          Track engagement and conversion metrics across all your AI-automated channels.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {[
          { title: "Total Reach", value: "24.5K", delta: "+12.5%", icon: Eye, color: "text-blue-500" },
          { title: "Engagement Rate", value: "4.8%", delta: "+1.2%", icon: TrendingUp, color: "text-emerald-500" },
          { title: "Follower Growth", value: "+842", delta: "-2.1%", icon: Users, color: "text-amber-500" },
          { title: "Link Clicks", value: "1,204", delta: "+18.4%", icon: MousePointerClick, color: "text-purple-500" },
        ].map((metric, i) => (
          <div key={i} className="rounded-xl border bg-card p-6 shadow space-y-2">
            <div className="flex items-center justify-between pb-2">
              <h3 className="tracking-tight text-sm font-medium">{metric.title}</h3>
              <metric.icon className={`h-4 w-4 ${metric.color}`} />
            </div>
            <div className="text-2xl font-bold">{metric.value}</div>
            <p className={metric.delta.startsWith("+") ? "text-xs text-emerald-500" : "text-xs text-red-500"}>
              {metric.delta} from last month
            </p>
          </div>
        ))}
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {/* Cross-Platform Engagement Area Chart */}
        <div className="rounded-xl border bg-card p-6 shadow">
          <h3 className="tracking-tight text-lg font-semibold mb-6">Cross-platform Engagement Tracker</h3>
          <div className="h-[350px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={engagementData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorLinkedin" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#0ea5e9" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#0ea5e9" stopOpacity={0}/>
                  </linearGradient>
                  <linearGradient id="colorInstagram" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ec4899" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#ec4899" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#333" />
                <XAxis dataKey="name" stroke="#888888" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis stroke="#888888" fontSize={12} tickLine={false} axisLine={false} tickFormatter={(value) => `${value}`} />
                <Tooltip 
                  contentStyle={{ backgroundColor: "#1f2937", border: "none", borderRadius: "8px", color: "#fff" }}
                  itemStyle={{ color: "#fff" }}
                />
                <Legend />
                <Area type="monotone" dataKey="linkedin" stroke="#0ea5e9" fillOpacity={1} fill="url(#colorLinkedin)" />
                <Area type="monotone" dataKey="instagram" stroke="#ec4899" fillOpacity={1} fill="url(#colorInstagram)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Funnel/Conversion Bar Chart */}
        <div className="rounded-xl border bg-card p-6 shadow">
          <h3 className="tracking-tight text-lg font-semibold mb-6">Weekly Conversions / Clicks</h3>
          <div className="h-[350px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={conversionData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#333" />
                <XAxis dataKey="name" stroke="#888888" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis stroke="#888888" fontSize={12} tickLine={false} axisLine={false} />
                <Tooltip 
                  cursor={{fill: 'rgba(255,255,255,0.1)'}}
                  contentStyle={{ backgroundColor: "#1f2937", border: "none", borderRadius: "8px", color: "#fff" }}
                />
                <Legend />
                <Bar dataKey="views" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="clicks" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
