"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { 
  LayoutDashboard, 
  PenTool, 
  CheckSquare, 
  CalendarDays, 
  BarChart3, 
  Settings 
} from "lucide-react";
import { cn } from "@/lib/utils"; // Assumes standard ShadCN utils exists

const navigation = [
  { name: "Dashboard", href: "/", icon: LayoutDashboard },
  { name: "Content Studio", href: "/studio", icon: PenTool },
  { name: "Approval Queue", href: "/approvals", icon: CheckSquare },
  { name: "Publishing", href: "/publishing", icon: CalendarDays },
  { name: "Analytics", href: "/analytics", icon: BarChart3 },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <div className="flex h-full w-64 flex-col border-r border-border bg-card pb-4 pt-5">
      <div className="flex flex-shrink-0 items-center px-6 mb-8">
        <h1 className="text-xl font-bold tracking-tight text-primary">
          Primacy <span className="text-muted-foreground font-medium">AI Agent</span>
        </h1>
      </div>
      
      <nav className="mt-5 flex-1 space-y-2 px-3">
        {navigation.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "group flex items-center rounded-md px-3 py-2.5 text-sm font-medium transition-colors",
                isActive 
                  ? "bg-primary/10 text-primary" 
                  : "text-muted-foreground hover:bg-muted hover:text-foreground"
              )}
            >
              <item.icon
                className={cn(
                  "mr-3 h-5 w-5 flex-shrink-0",
                  isActive ? "text-primary" : "text-muted-foreground group-hover:text-foreground"
                )}
                aria-hidden="true"
              />
              {item.name}
            </Link>
          );
        })}
      </nav>

      <div className="px-3 mt-auto">
        <Link
          href="/settings"
          className="group flex items-center rounded-md px-3 py-2.5 text-sm font-medium text-muted-foreground hover:bg-muted hover:text-foreground"
        >
          <Settings className="mr-3 h-5 w-5 flex-shrink-0 text-muted-foreground group-hover:text-foreground" />
          Settings
        </Link>
      </div>
    </div>
  );
}
