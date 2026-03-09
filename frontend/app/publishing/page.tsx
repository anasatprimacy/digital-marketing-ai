"use client";

import { useState } from "react";
import FullCalendar from "@fullcalendar/react";
import dayGridPlugin from "@fullcalendar/daygrid";
import timeGridPlugin from "@fullcalendar/timegrid";
import interactionPlugin from "@fullcalendar/interaction";
import { format } from "date-fns";
import { Calendar as CalendarIcon, Send } from "lucide-react";
import { MarketingAPI } from "@/lib/api";

export default function PublishingScheduler() {
  const [selectedDate, setSelectedDate] = useState<Date | null>(new Date());
  const [selectedPostId, setSelectedPostId] = useState<string>("");

  // Mock Events from DB
  const [events, setEvents] = useState([
    {
      id: "1",
      title: "[LinkedIn] AI Automation Launch",
      date: format(new Date(), "yyyy-MM-dd") + "T10:00:00",
      backgroundColor: "#0ea5e9", // Tailwind blue-500
      borderColor: "#0ea5e9",
    },
    {
      id: "2",
      title: "[Instagram] Branding Refresh",
      date: format(new Date(new Date().setDate(new Date().getDate() + 2)), "yyyy-MM-dd") + "T14:30:00",
      backgroundColor: "#ec4899", // Tailwind pink-500
      borderColor: "#ec4899",
    }
  ]);

  const handleDateClick = (arg: any) => {
    setSelectedDate(arg.date);
  };

  const handleScheduleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedDate || !selectedPostId) return;

    try {
      // Pass the selectedDate as ISO string to our API to invoke the Celery apply_async scheduler
      await MarketingAPI.publishPost(parseInt(selectedPostId), selectedDate.toISOString());
      
      // Update calendar UI
      setEvents([
        ...events,
        {
          id: Math.random().toString(),
          title: `[Scheduled] Post ID: ${selectedPostId}`,
          date: format(selectedDate, "yyyy-MM-dd") + "T" + format(selectedDate, "HH:mm:ss"),
          backgroundColor: "#10b981", // emerald-500
          borderColor: "#10b981",
        }
      ]);
      setSelectedPostId("");
      
    } catch (error) {
      console.error("Failed to schedule:", error);
    }
  };

  return (
    <div className="flex-1 space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Publishing Scheduler</h2>
        <p className="text-muted-foreground">
          Manage your content calendar and dispatch approved posts to social APIs.
        </p>
      </div>

      <div className="flex flex-col xl:flex-row gap-6">
        {/* Calendar View */}
        <div className="flex-1 rounded-xl border bg-card p-6 shadow">
          <FullCalendar
            plugins={[dayGridPlugin, timeGridPlugin, interactionPlugin]}
            initialView="dayGridMonth"
            headerToolbar={{
              left: "prev,next today",
              center: "title",
              right: "dayGridMonth,timeGridWeek,timeGridDay",
            }}
            events={events}
            dateClick={handleDateClick}
            height="700px"
          />
        </div>

        {/* Scheduling Form */}
        <div className="w-full xl:w-96 rounded-xl border bg-card p-6 shadow space-y-6 flex flex-col h-fit">
          <div className="border-b pb-4">
            <h3 className="tracking-tight text-lg font-semibold flex items-center">
              <CalendarIcon className="w-5 h-5 mr-2 text-primary" />
              Schedule Post
            </h3>
          </div>

          <form onSubmit={handleScheduleSubmit} className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium leading-none">Select Target Date & Time</label>
              <div className="p-3 border rounded-md bg-muted/50 text-sm flex items-center">
                {selectedDate ? format(selectedDate, "PPP 'at' p") : "Click calendar to select date"}
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium leading-none">Approved Post ID</label>
              <input
                type="number"
                placeholder="E.g., 102"
                value={selectedPostId}
                onChange={(e) => setSelectedPostId(e.target.value)}
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                required
              />
              <p className="text-xs text-muted-foreground">Normally this is a dropdown of DB approved posts.</p>
            </div>

            <button 
              type="submit" 
              disabled={!selectedDate || !selectedPostId}
              className="w-full inline-flex items-center justify-center rounded-md text-sm font-medium ring-offset-background transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 bg-primary text-primary-foreground hover:bg-primary/90 h-10 px-4 py-2 disabled:pointer-events-none disabled:opacity-50 mt-4"
            >
              <Send className="mr-2 h-4 w-4" /> Schedule to Celery Queue
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
