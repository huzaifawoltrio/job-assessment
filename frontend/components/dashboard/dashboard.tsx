"use client";

/**
 * Main Dashboard Component
 * Healthcare Risk Assessment Dashboard with patient data and scoring
 */
import { useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/lib/store/hooks";
import { runAssessment, clearError } from "@/lib/store/slices/assessmentSlice";
import { DashboardHeader } from "./dashboard-header";
import { SummaryCards } from "./summary-cards";
import { PatientTable } from "./patient-table";
import { AlertLists } from "./alert-lists";
import { SubmissionPanel } from "./submission-panel";

export function Dashboard() {
  const dispatch = useAppDispatch();
  const { error, isRunningAssessment, patients } = useAppSelector(
    (state) => state.assessment
  );

  // Auto-fetch assessment on mount
  useEffect(() => {
    if (patients.length === 0 && !isRunningAssessment) {
      dispatch(runAssessment());
    }
  }, [dispatch, patients.length, isRunningAssessment]);

  return (
    <div className="min-h-screen bg-background">
      <DashboardHeader />
      
      <main className="container mx-auto px-4 py-8 space-y-8">
        {/* Error Banner */}
        {error && (
          <div className="bg-destructive/10 border border-destructive/20 rounded-lg p-4 flex items-center justify-between">
            <p className="text-destructive text-sm">{error}</p>
            <button
              onClick={() => dispatch(clearError())}
              className="text-destructive hover:text-destructive/80 text-sm font-medium"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Summary Statistics */}
        <SummaryCards />

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Patient Table - Takes 2 columns */}
          <div className="lg:col-span-2">
            <PatientTable />
          </div>

          {/* Sidebar - Alert Lists & Submission */}
          <div className="space-y-6">
            <AlertLists />
            <SubmissionPanel />
          </div>
        </div>
      </main>
    </div>
  );
}
