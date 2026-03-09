"use client";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { topicsApi } from "@/lib/api";
import { Loader2, Lightbulb, Plus, Trash2, RefreshCw, Zap } from "lucide-react";
import toast from "react-hot-toast";
import { cn } from "@/lib/utils";

export default function TopicsPage() {
  const [newTopic, setNewTopic] = useState("");
  const queryClient = useQueryClient();

  const { data: topics, isLoading } = useQuery({
    queryKey: ["topics"],
    queryFn: () => topicsApi.getSuggestions(20),
  });

  const generateMutation = useMutation({
    mutationFn: topicsApi.generateTopics,
    onSuccess: () => {
      toast.success("Trend refresh triggered! Check back in ~60 seconds.");
      setTimeout(() => queryClient.invalidateQueries({ queryKey: ["topics"] }), 30000);
    },
    onError: () => toast.error("Failed to trigger refresh"),
  });

  const createMutation = useMutation({
    mutationFn: (title: string) => topicsApi.createManual({ title }),
    onSuccess: () => {
      toast.success("Topic added!");
      setNewTopic("");
      queryClient.invalidateQueries({ queryKey: ["topics"] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: topicsApi.delete,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["topics"] }),
  });

  return (
    <div className="space-y-8 animate-slide-up">
      <div className="flex items-start justify-between flex-wrap gap-4">
        <div>
          <h1 className="text-3xl font-bold gradient-text">Topic Ideas</h1>
          <p className="text-muted-foreground mt-1">AI-curated trending topics tailored to Primacy Infotech.</p>
        </div>
        <button
          onClick={() => generateMutation.mutate()}
          disabled={generateMutation.isPending}
          className="flex items-center gap-2 px-4 py-2.5 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white rounded-xl font-medium text-sm transition-all shadow-lg"
        >
          {generateMutation.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
          Refresh AI Trends
        </button>
      </div>

      {/* Manual add */}
      <div className="glass-card p-4 flex items-center gap-3">
        <Plus className="w-4 h-4 text-muted-foreground flex-shrink-0" />
        <input
          value={newTopic}
          onChange={e => setNewTopic(e.target.value)}
          onKeyDown={e => e.key === "Enter" && newTopic.trim() && createMutation.mutate(newTopic.trim())}
          placeholder="Add a custom topic and press Enter..."
          className="flex-1 bg-transparent text-sm text-foreground placeholder:text-muted-foreground focus:outline-none"
        />
        <button
          onClick={() => newTopic.trim() && createMutation.mutate(newTopic.trim())}
          className="text-xs px-3 py-1.5 bg-primary/20 hover:bg-primary/30 border border-primary/30 rounded-lg text-primary font-medium"
        >
          Add
        </button>
      </div>

      {/* Topics List */}
      {isLoading ? (
        <div className="flex items-center justify-center h-48">
          <Loader2 className="w-8 h-8 animate-spin text-primary" />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {topics?.map((topic: any) => (
            <div key={topic.id} className="glass-card p-4 flex items-start gap-3 hover:border-white/20 transition-all group">
              <div className="w-8 h-8 rounded-lg bg-indigo-500/10 flex items-center justify-center flex-shrink-0 mt-0.5">
                {topic.source === "ai_trend" ? <Zap className="w-4 h-4 text-indigo-400" /> : <Lightbulb className="w-4 h-4 text-yellow-400" />}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-foreground">{topic.title}</p>
                {topic.description && <p className="text-xs text-muted-foreground mt-1 line-clamp-2">{topic.description}</p>}
                <div className="flex items-center gap-2 mt-2">
                  <span className={cn("text-[10px] px-1.5 py-0.5 rounded-full border font-medium",
                    topic.source === "ai_trend" ? "bg-indigo-500/10 text-indigo-400 border-indigo-500/20" : "bg-yellow-500/10 text-yellow-400 border-yellow-500/20")}>
                    {topic.source === "ai_trend" ? "AI Trend" : "Manual"}
                  </span>
                  {topic.relevance_score && (
                    <span className="text-[10px] text-muted-foreground">Score: {(topic.relevance_score * 100).toFixed(0)}%</span>
                  )}
                </div>
              </div>
              <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                <a href={`/generate?topic=${encodeURIComponent(topic.title)}`}
                  className="text-xs px-2.5 py-1 bg-primary/15 hover:bg-primary/25 border border-primary/30 rounded-lg text-primary font-medium transition-all">
                  Generate
                </a>
                <button onClick={() => deleteMutation.mutate(topic.id)}
                  className="w-7 h-7 flex items-center justify-center hover:bg-red-500/20 rounded-lg text-muted-foreground hover:text-red-400 transition-all">
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          ))}
          {topics?.length === 0 && (
            <div className="col-span-full glass-card p-12 text-center">
              <Lightbulb className="w-10 h-10 text-muted-foreground mx-auto mb-4" />
              <p className="text-muted-foreground">No topics yet. Click "Refresh AI Trends" to generate suggestions!</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
