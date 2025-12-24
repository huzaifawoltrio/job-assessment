"use client";

/**
 * Dashboard Header Component
 * Title, description, and action buttons
 */
import { useAppDispatch, useAppSelector } from "@/lib/store/hooks";
import { runAssessment, resetAssessment } from "@/lib/store/slices/assessmentSlice";
import { Button } from "@/components/ui/button";
import { RefreshCwIcon, ActivityIcon, Loader2Icon } from "lucide-react";

export function DashboardHeader() {
  const dispatch = useAppDispatch();
  const { isRunningAssessment, summary } = useAppSelector((state) => state.assessment);

  return (
    <header className="border-b bg-card">
      <div className="container mx-auto px-4 py-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          {/* Title & Description */}
          <div className="flex items-center gap-3">
            <div className="p-2 bg-primary/10 rounded-lg">
              <ActivityIcon className="h-6 w-6 text-primary" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-foreground">
                Healthcare Risk Assessment
              </h1>
              <p className="text-sm text-muted-foreground">
                Patient risk scoring and analysis dashboard
              </p>
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center gap-3">
            {summary && (
              <span className="text-sm text-muted-foreground">
                {summary.total_patients} patients analyzed
              </span>
            )}
            <Button
              variant="outline"
              size="sm"
              onClick={() => dispatch(resetAssessment())}
              disabled={isRunningAssessment}
            >
              Reset
            </Button>
            <Button
              size="sm"
              onClick={() => dispatch(runAssessment())}
              disabled={isRunningAssessment}
            >
              {isRunningAssessment ? (
                <>
                  <Loader2Icon className="h-4 w-4 animate-spin mr-2" />
                  Analyzing...
                </>
              ) : (
                <>
                  <RefreshCwIcon className="h-4 w-4 mr-2" />
                  Refresh Data
                </>
              )}
            </Button>
          </div>
        </div>
      </div>
    </header>
  );
}
