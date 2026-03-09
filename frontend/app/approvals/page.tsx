"use client";

import { useState } from "react";
import { MarketingAPI, Post } from "@/lib/api";
import { CheckCircle2, XCircle, Clock } from "lucide-react";

export default function ApprovalQueue() {
  // Mock data falling back from API for UI scaffolding
  const [pendingPosts, setPendingPosts] = useState<Post[]>([
    {
      id: 101,
      content: "Marketing is evolving. Learn how custom AI Agents can supercharge your outreach. #PrimacyAI #Automation #FutureOfWork",
      image_url: "/media/generated/mock1.png",
      platform: "linkedin",
      status: "pending_approval",
      created_at: new Date().toISOString()
    },
    {
      id: 102,
      content: "Automate everything. Regret nothing. 🚀 Contact Primacy Infotech today.",
      image_url: null,
      platform: "instagram",
      status: "pending_approval",
      created_at: new Date().toISOString()
    }
  ]);

  const handleAction = async (id: number, approved: boolean) => {
    try {
      await MarketingAPI.approvePost(id, approved);
      // Remove from list
      setPendingPosts((prev) => prev.filter(p => p.id !== id));
    } catch (error) {
      console.error("Action failed:", error);
    }
  };

  return (
    <div className="flex-1 space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Approval Queue</h2>
        <p className="text-muted-foreground">
          Review AI generated content to ensure it meets brand compliance before publishing.
        </p>
      </div>

      <div className="space-y-4">
        {pendingPosts.length === 0 ? (
          <div className="p-12 text-center rounded-xl border border-dashed text-muted-foreground">
            <CheckCircle2 className="mx-auto h-8 w-8 mb-4 text-emerald-500/50" />
            <p>Queue is clear! Everything is approved.</p>
          </div>
        ) : (
          pendingPosts.map((post) => (
            <div key={post.id} className="rounded-xl border bg-card p-6 shadow flex flex-col md:flex-row gap-6">
              
              {/* Media Preview Column */}
              <div className="w-full md:w-1/3 min-h-[150px] bg-muted rounded-md flex items-center justify-center border border-dashed relative overflow-hidden">
                {post.image_url ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={post.image_url} alt="Post preview" className="object-cover w-full h-full" />
                ) : (
                  <span className="text-xs text-muted-foreground uppercase opacity-50 font-bold tracking-widest">
                    Text-Only Payload
                  </span>
                )}
                <div className="absolute top-2 left-2 px-2 py-1 bg-black/50 text-white rounded text-xs font-semibold uppercase backdrop-blur-sm">
                  {post.platform}
                </div>
              </div>

              {/* Text & Actions Column */}
              <div className="flex-1 flex flex-col space-y-4">
                <div className="flex items-center text-sm text-yellow-600 font-medium">
                  <Clock className="w-4 h-4 mr-2" /> Pending Review
                </div>
                
                <p className="text-sm flex-1 whitespace-pre-wrap leading-relaxed">
                  {post.content}
                </p>
                
                <div className="flex items-center gap-3 pt-4 border-t">
                  <button 
                    onClick={() => handleAction(post.id, true)}
                    className="inline-flex items-center justify-center rounded-md text-sm font-medium bg-emerald-600 text-white hover:bg-emerald-700 h-9 px-4 py-2"
                  >
                    <CheckCircle2 className="w-4 h-4 mr-2" /> Approve
                  </button>
                  <button 
                    onClick={() => handleAction(post.id, false)}
                    className="inline-flex items-center justify-center rounded-md text-sm font-medium border border-input hover:bg-red-50 hover:text-red-900 border-red-200 h-9 px-4 py-2"
                  >
                    <XCircle className="w-4 h-4 mr-2" /> Reject
                  </button>
                  <button className="text-sm text-muted-foreground hover:underline ml-auto">
                    Edit Copy
                  </button>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
