"use client";

import { useState } from "react";
import { MarketingAPI, Post } from "@/lib/api";
import { Loader2, Image as ImageIcon, Send } from "lucide-react";

export default function ContentStudio() {
  const [theme, setTheme] = useState("");
  const [platform, setPlatform] = useState("linkedin");
  const [brandStyle, setBrandStyle] = useState("Corporate Modern");
  
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedPost, setGeneratedPost] = useState<Post | null>(null);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!theme) return;
    
    setIsGenerating(true);
    try {
      // 1. Generate Text Copy
      const postResponse = await MarketingAPI.generatePost(theme, platform, true);
      
      // 2. Generate Brand Image separately and link
      const imageResponse = await MarketingAPI.generateImage(theme, platform, brandStyle, postResponse.id);
      
      setGeneratedPost({
        ...postResponse,
        image_url: imageResponse.image_url
      });
      
    } catch (error) {
      console.error("Generation failed:", error);
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div className="flex-1 space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Content Studio</h2>
        <p className="text-muted-foreground">
          Use the AI Agent to generate highly-targeted social media copy and imagery.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {/* Input Form Column */}
        <div className="rounded-xl border bg-card p-6 shadow space-y-4 h-fit">
          <form onSubmit={handleGenerate} className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70">
                Topic or Theme
              </label>
              <textarea 
                className="flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                placeholder="E.g., How Custom AI Agents map to Marketing Success..."
                value={theme}
                onChange={(e) => setTheme(e.target.value)}
                required
              />
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium leading-none">Platform Target</label>
              <select 
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                value={platform}
                onChange={(e) => setPlatform(e.target.value)}
              >
                <option value="linkedin">LinkedIn</option>
                <option value="instagram">Instagram</option>
                <option value="facebook">Facebook</option>
                <option value="blog">SEO Blog</option>
              </select>
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium leading-none">Visual Brand Style</label>
              <select 
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                value={brandStyle}
                onChange={(e) => setBrandStyle(e.target.value)}
              >
                <option value="Corporate Modern">Corporate Modern (Electric Blue & White)</option>
                <option value="Tech Minimalist">Tech Minimalist (Sharp vectors, sleek greys)</option>
                <option value="Community Focused">Community Focused (Warm, inviting, photographic)</option>
              </select>
            </div>

            <button 
              type="submit" 
              disabled={isGenerating || !theme}
              className="w-full inline-flex items-center justify-center rounded-md text-sm font-medium ring-offset-background transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 bg-primary text-primary-foreground hover:bg-primary/90 h-10 px-4 py-2 disabled:pointer-events-none disabled:opacity-50"
            >
              {isGenerating ? (
                <><Loader2 className="mr-2 h-4 w-4 border-2 border-current animate-spin rounded-full" /> Generating Agent Context...</>
              ) : (
                <><Send className="mr-2 h-4 w-4" /> Generate Campaign</>
              )}
            </button>
          </form>
        </div>

        {/* Output Preview Column */}
        <div className="rounded-xl border bg-card p-6 shadow h-fit min-h-[500px] flex flex-col">
          <h3 className="tracking-tight text-lg font-semibold border-b pb-4 mb-4">AI Output</h3>
          
          {isGenerating ? (
            <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground animate-pulse">
              <div className="w-16 h-16 border-4 border-t-primary rounded-full animate-spin mb-4 border-muted"></div>
              <p>Consulting RAG Knowledge Base & creating images...</p>
            </div>
          ) : generatedPost ? (
            <div className="space-y-6 overflow-y-auto">
              {/* Image Preview */}
              <div className="relative w-full h-48 bg-muted rounded-md overflow-hidden flex items-center justify-center">
                {generatedPost.image_url ? (
                  // Uses standard img tag or would use next/image
                  // eslint-disable-next-line @next/next/no-img-element
                  <img 
                    src={generatedPost.image_url} 
                    alt="AI Generated Banner" 
                    className="object-cover w-full h-full"
                  />
                ) : (
                  <div className="flex flex-col items-center">
                    <ImageIcon className="h-8 w-8 text-muted-foreground mb-2" />
                    <span className="text-sm text-muted-foreground">No image generated</span>
                  </div>
                )}
              </div>
              
              {/* Text Preview */}
              <div className="space-y-2">
                <label className="text-sm font-medium leading-none">Generated Copy ({generatedPost.platform.toUpperCase()})</label>
                <textarea 
                  className="flex min-h-[250px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  value={generatedPost.content}
                  readOnly
                />
              </div>
              
              <button className="w-full inline-flex items-center justify-center rounded-md text-sm font-medium border border-input bg-background hover:bg-accent hover:text-accent-foreground h-10 px-4 py-2">
                Send to Approval Queue
              </button>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground">
              <p>Fill out the parameters and hit generate to see magic.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
