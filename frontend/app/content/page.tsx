"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { contentApi, approvalApi, scheduleApi } from "@/lib/api";
import { Check, X, RefreshCw, Calendar, Trash2, Image, Loader2 } from "lucide-react";
import toast from "react-hot-toast";
import { cn, formatDate, truncate } from "@/lib/utils";

const STATUS_FILTERS = ["all", "pending", "approved", "rejected", "scheduled", "published"];
const PLATFORM_FILTERS = ["all", "linkedin", "instagram", "facebook", "blog"];

export default function ContentPage() {
  const [statusFilter, setStatusFilter] = useState("all");
  const [platformFilter, setPlatformFilter] = useState("all");
  const [selected, setSelected] = useState<any>(null);
  const [scheduleDate, setScheduleDate] = useState("");
  const queryClient = useQueryClient();

  const { data: content, isLoading } = useQuery({
    queryKey: ["content", statusFilter, platformFilter],
    queryFn: () =>
      contentApi.list({
        status: statusFilter === "all" ? undefined : statusFilter,
        platform: platformFilter === "all" ? undefined : platformFilter,
        limit: 50,
      }),
  });

  const approveMutation = useMutation({
    mutationFn: ({ id, action }: { id: string; action: string }) =>
      approvalApi.review(id, action),
    onSuccess: (_, vars) => {
      toast.success(`Content ${vars.action}!`);
      queryClient.invalidateQueries({ queryKey: ["content"] });
      setSelected(null);
    },
    onError: () => toast.error("Action failed"),
  });

  const scheduleMutation = useMutation({
    mutationFn: (data: { content_id: string; scheduled_for: string; platform: string }) =>
      scheduleApi.create(data),
    onSuccess: () => {
      toast.success("Post scheduled!");
      queryClient.invalidateQueries({ queryKey: ["content"] });
      setSelected(null);
    },
  });

  return (
    <div className="space-y-6 animate-slide-up">
      <div>
        <h1 className="text-3xl font-bold gradient-text">Content Library</h1>
        <p className="text-muted-foreground mt-1">Review, approve, and schedule your AI-generated content.</p>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3">
        <div className="flex gap-1 glass-card px-2 py-1.5">
          {STATUS_FILTERS.map(s => (
            <button key={s} onClick={() => setStatusFilter(s)}
              className={cn("text-xs px-2.5 py-1 rounded-md capitalize transition-all",
                statusFilter === s ? "bg-primary text-white" : "text-muted-foreground hover:text-white")}>
              {s}
            </button>
          ))}
        </div>
        <div className="flex gap-1 glass-card px-2 py-1.5">
          {PLATFORM_FILTERS.map(p => (
            <button key={p} onClick={() => setPlatformFilter(p)}
              className={cn("text-xs px-2.5 py-1 rounded-md capitalize transition-all",
                platformFilter === p ? "bg-accent text-white" : "text-muted-foreground hover:text-white")}>
              {p}
            </button>
          ))}
        </div>
      </div>

      {/* Content Grid */}
      {isLoading ? (
        <div className="flex items-center justify-center h-48">
          <Loader2 className="w-8 h-8 animate-spin text-primary" />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {content?.map((piece: any) => (
            <div
              key={piece.id}
              onClick={() => setSelected(piece)}
              className="glass-card p-5 cursor-pointer hover:border-white/25 hover:shadow-lg transition-all duration-200 group"
            >
              {/* Image preview */}
              {piece.image_url && (
                <div className="w-full h-32 rounded-lg overflow-hidden mb-3 bg-muted/30">
                  <img src={`http://localhost:8000${piece.image_url}`} alt="post" className="w-full h-full object-cover" />
                </div>
              )}
              {!piece.image_url && (
                <div className="w-full h-20 rounded-lg bg-gradient-to-br from-indigo-500/10 to-purple-500/10 border border-white/5 mb-3 flex items-center justify-center">
                  <Image className="w-6 h-6 text-muted-foreground" />
                </div>
              )}

              {/* Badges */}
              <div className="flex items-center gap-1.5 mb-2 flex-wrap">
                <span className={cn("text-[10px] px-2 py-0.5 rounded-full font-medium", `platform-${piece.platform}`)}>
                  {piece.platform}
                </span>
                <span className={cn("text-[10px] px-2 py-0.5 rounded-full font-medium", `status-${piece.status}`)}>
                  {piece.status}
                </span>
              </div>

              {/* Content preview */}
              <p className="text-xs text-foreground leading-relaxed">{truncate(piece.body, 120)}</p>
              {piece.hashtags?.length > 0 && (
                <p className="text-[10px] text-indigo-400 mt-2">{piece.hashtags.slice(0, 3).map((h: string) => `#${h}`).join(" ")}</p>
              )}
              <p className="text-[10px] text-muted-foreground mt-3">{formatDate(piece.created_at)}</p>

              {/* Quick approve (pending only) */}
              {piece.status === "pending" && (
                <div className="flex gap-2 mt-3 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button
                    onClick={e => { e.stopPropagation(); approveMutation.mutate({ id: piece.id, action: "approved" }); }}
                    className="flex-1 flex items-center justify-center gap-1 py-1.5 bg-emerald-500/20 hover:bg-emerald-500/30 border border-emerald-500/30 rounded-lg text-emerald-400 text-xs font-medium transition-all"
                  >
                    <Check className="w-3 h-3" /> Approve
                  </button>
                  <button
                    onClick={e => { e.stopPropagation(); approveMutation.mutate({ id: piece.id, action: "rejected" }); }}
                    className="flex items-center justify-center gap-1 px-3 py-1.5 bg-red-500/20 hover:bg-red-500/30 border border-red-500/30 rounded-lg text-red-400 text-xs font-medium transition-all"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </div>
              )}
            </div>
          ))}

          {content?.length === 0 && (
            <div className="col-span-full glass-card p-12 text-center">
              <p className="text-muted-foreground">No content found. Generate some from the Generate page!</p>
            </div>
          )}
        </div>
      )}

      {/* Detail Modal */}
      {selected && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 p-4 animate-fade-in"
          onClick={() => setSelected(null)}>
          <div className="glass-card p-6 max-w-xl w-full max-h-[85vh] overflow-y-auto"
            onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <div className="flex gap-2">
                <span className={cn("text-[10px] px-2 py-0.5 rounded-full font-medium", `platform-${selected.platform}`)}>{selected.platform}</span>
                <span className={cn("text-[10px] px-2 py-0.5 rounded-full font-medium", `status-${selected.status}`)}>{selected.status}</span>
              </div>
              <button onClick={() => setSelected(null)} className="text-muted-foreground hover:text-white"><X className="w-4 h-4" /></button>
            </div>

            {selected.image_url && (
              <img src={`http://localhost:8000${selected.image_url}`} alt="post" className="w-full rounded-xl mb-4 object-cover max-h-52" />
            )}
            {selected.title && <h3 className="text-base font-semibold text-white mb-2">{selected.title}</h3>}
            <p className="text-sm text-foreground leading-relaxed whitespace-pre-wrap">{selected.body}</p>
            {selected.hashtags?.length > 0 && (
              <p className="text-xs text-indigo-400 mt-3">{selected.hashtags.map((h: string) => `#${h}`).join(" ")}</p>
            )}
            {selected.cta && <p className="text-xs text-purple-400 mt-2">👉 {selected.cta}</p>}

            {/* Actions */}
            <div className="mt-5 space-y-3">
              {selected.status === "pending" && (
                <div className="flex gap-2">
                  <button
                    onClick={() => approveMutation.mutate({ id: selected.id, action: "approved" })}
                    className="flex-1 flex items-center justify-center gap-2 py-2.5 bg-emerald-500/20 hover:bg-emerald-500/30 border border-emerald-500/30 rounded-xl text-emerald-400 text-sm font-medium transition-all"
                  >
                    <Check className="w-4 h-4" /> Approve
                  </button>
                  <button
                    onClick={() => approveMutation.mutate({ id: selected.id, action: "revision_requested" })}
                    className="flex items-center justify-center gap-2 px-4 py-2.5 bg-yellow-500/20 hover:bg-yellow-500/30 border border-yellow-500/30 rounded-xl text-yellow-400 text-sm font-medium"
                  >
                    <RefreshCw className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => approveMutation.mutate({ id: selected.id, action: "rejected" })}
                    className="flex items-center justify-center gap-2 px-4 py-2.5 bg-red-500/20 hover:bg-red-500/30 border border-red-500/30 rounded-xl text-red-400 text-sm font-medium"
                  >
                    <X className="w-4 h-4" />
                  </button>
                </div>
              )}

              {selected.status === "approved" && (
                <div className="space-y-2">
                  <p className="text-xs text-muted-foreground">Schedule for:</p>
                  <div className="flex gap-2">
                    <input
                      type="datetime-local"
                      value={scheduleDate}
                      onChange={e => setScheduleDate(e.target.value)}
                      className="flex-1 bg-muted/30 border border-white/10 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-primary/50"
                    />
                    <button
                      onClick={() => scheduleMutation.mutate({ content_id: selected.id, scheduled_for: scheduleDate, platform: selected.platform })}
                      disabled={!scheduleDate}
                      className="flex items-center gap-2 px-4 py-2 bg-blue-500/20 hover:bg-blue-500/30 border border-blue-500/30 rounded-lg text-blue-400 text-sm font-medium disabled:opacity-50"
                    >
                      <Calendar className="w-4 h-4" /> Schedule
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
