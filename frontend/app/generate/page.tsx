"use client";
import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { topicsApi, contentApi } from "@/lib/api";
import { Wand2, Loader2, Sparkles, Check } from "lucide-react";
import toast from "react-hot-toast";
import { cn } from "@/lib/utils";

const PLATFORMS = [
  { id: "linkedin", label: "LinkedIn", emoji: "💼" },
  { id: "instagram", label: "Instagram", emoji: "📸" },
  { id: "facebook", label: "Facebook", emoji: "📘" },
  { id: "blog", label: "SEO Blog", emoji: "📝" },
];

const TONES = ["professional", "casual", "witty", "inspirational", "educational"];

export default function GeneratePage() {
  const [selectedPlatforms, setSelectedPlatforms] = useState<string[]>(["linkedin"]);
  const [topicText, setTopicText] = useState("");
  const [selectedTopicId, setSelectedTopicId] = useState<string | null>(null);
  const [generateImage, setGenerateImage] = useState(true);
  const [tone, setTone] = useState("professional");

  const { data: topics } = useQuery({ queryKey: ["topics"], queryFn: () => topicsApi.getSuggestions(10) });

  const generateMutation = useMutation({
    mutationFn: () =>
      contentApi.generate({
        topic_id: selectedTopicId ?? undefined,
        topic_text: topicText || undefined,
        platforms: selectedPlatforms,
        generate_image: generateImage,
        tone_override: tone,
      }),
    onSuccess: () => {
      toast.success("✨ Content generation started! Check the Content Library in ~30 seconds.");
    },
    onError: () => toast.error("Generation failed. Check your API key configuration."),
  });

  const togglePlatform = (id: string) => {
    setSelectedPlatforms(prev =>
      prev.includes(id) ? prev.filter(p => p !== id) : [...prev, id]
    );
  };

  const canGenerate = (topicText.trim() || selectedTopicId) && selectedPlatforms.length > 0;

  return (
    <div className="max-w-3xl mx-auto space-y-8 animate-slide-up">
      <div>
        <h1 className="text-3xl font-bold gradient-text">Generate Content</h1>
        <p className="text-muted-foreground mt-1">AI creates platform-specific posts + marketing images in one click.</p>
      </div>

      {/* Topic Input */}
      <div className="glass-card p-6 space-y-4">
        <h2 className="text-sm font-semibold text-white flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-indigo-400" /> Topic
        </h2>
        <textarea
          value={topicText}
          onChange={e => { setTopicText(e.target.value); setSelectedTopicId(null); }}
          placeholder="Type a topic, e.g. 'How AI is transforming digital marketing in 2025'..."
          className="w-full bg-muted/30 border border-white/10 rounded-xl p-4 text-sm text-foreground placeholder:text-muted-foreground resize-none focus:outline-none focus:border-primary/50 transition-colors"
          rows={3}
        />
        {topics && topics.length > 0 && (
          <div>
            <p className="text-xs text-muted-foreground mb-2">Or pick an AI-suggested topic:</p>
            <div className="flex flex-wrap gap-2">
              {topics.slice(0, 5).map((t: any) => (
                <button
                  key={t.id}
                  onClick={() => { setSelectedTopicId(t.id); setTopicText(t.title); }}
                  className={cn(
                    "text-xs px-3 py-1.5 rounded-full border transition-all",
                    selectedTopicId === t.id
                      ? "bg-primary/20 border-primary text-primary"
                      : "border-white/10 text-muted-foreground hover:border-white/30 hover:text-foreground"
                  )}
                >
                  {t.title.length > 50 ? t.title.slice(0, 50) + "..." : t.title}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Platform Selection */}
      <div className="glass-card p-6 space-y-4">
        <h2 className="text-sm font-semibold text-white">Platforms</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {PLATFORMS.map(({ id, label, emoji }) => {
            const active = selectedPlatforms.includes(id);
            return (
              <button key={id} onClick={() => togglePlatform(id)}
                className={cn(
                  "relative flex flex-col items-center gap-2 p-4 rounded-xl border transition-all duration-200",
                  active
                    ? "bg-primary/15 border-primary/50 text-white"
                    : "border-white/10 text-muted-foreground hover:border-white/30 hover:text-foreground"
                )}>
                {active && <Check className="absolute top-2 right-2 w-3 h-3 text-primary" />}
                <span className="text-2xl">{emoji}</span>
                <span className="text-xs font-medium">{label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Options */}
      <div className="glass-card p-6 space-y-4">
        <h2 className="text-sm font-semibold text-white">Options</h2>
        <div className="flex flex-wrap gap-3">
          {TONES.map(t => (
            <button key={t} onClick={() => setTone(t)}
              className={cn(
                "text-xs px-3 py-1.5 rounded-full border transition-all capitalize",
                tone === t
                  ? "bg-accent/20 border-accent text-accent"
                  : "border-white/10 text-muted-foreground hover:border-white/30"
              )}>
              {t}
            </button>
          ))}
        </div>
        <label className="flex items-center gap-3 cursor-pointer">
          <div
            onClick={() => setGenerateImage(v => !v)}
            className={cn("w-10 h-5 rounded-full transition-all duration-300 relative", generateImage ? "bg-primary" : "bg-muted")}
          >
            <div className={cn("absolute top-0.5 w-4 h-4 bg-white rounded-full shadow transition-all duration-300", generateImage ? "left-5" : "left-0.5")} />
          </div>
          <span className="text-sm text-foreground">Generate marketing image (DALL-E 3)</span>
        </label>
      </div>

      {/* Generate Button */}
      <button
        onClick={() => generateMutation.mutate()}
        disabled={!canGenerate || generateMutation.isPending}
        className={cn(
          "w-full flex items-center justify-center gap-3 py-4 rounded-xl font-semibold text-sm transition-all duration-300 shadow-lg",
          canGenerate
            ? "bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white hover:shadow-[0_0_30px_rgba(99,102,241,0.4)] animate-pulse-glow"
            : "bg-muted text-muted-foreground cursor-not-allowed"
        )}
      >
        {generateMutation.isPending ? (
          <><Loader2 className="w-5 h-5 animate-spin" /> Generating with AI...</>
        ) : (
          <><Wand2 className="w-5 h-5" /> Generate Content for {selectedPlatforms.length} Platform{selectedPlatforms.length !== 1 ? "s" : ""}</>
        )}
      </button>
    </div>
  );
}
