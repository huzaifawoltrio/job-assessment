"use client";

/**
 * Submission Panel Component
 * Submit assessment and view results
 */
import { useAppDispatch, useAppSelector } from "@/lib/store/hooks";
import { submitAssessment, runAndSubmit, clearSubmissionResult } from "@/lib/store/slices/assessmentSlice";
import { Card, CardContent, CardHeader, CardTitle, CardDescription, CardFooter } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  SendIcon, 
  Loader2Icon, 
  CheckCircleIcon, 
  XCircleIcon,
  TrophyIcon,
  TargetIcon,
  XIcon
} from "lucide-react";

export function SubmissionPanel() {
  const dispatch = useAppDispatch();
  const { 
    alertLists, 
    submissionResult, 
    isSubmitting, 
    isRunningAssessment,
    patients 
  } = useAppSelector((state) => state.assessment);

  const hasData = patients.length > 0;
  const isLoading = isSubmitting || isRunningAssessment;

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <TargetIcon className="h-5 w-5 text-primary" />
          Submit Assessment
        </CardTitle>
        <CardDescription>
          Submit your analysis to the DemoMed API
        </CardDescription>
      </CardHeader>
      
      <CardContent className="space-y-4">
        {/* Submission Summary */}
        {hasData && (
          <div className="text-sm space-y-1 p-3 bg-muted/50 rounded-lg">
            <div className="flex justify-between">
              <span className="text-muted-foreground">High-risk patients:</span>
              <span className="font-medium">{alertLists.high_risk_patients.length}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Fever patients:</span>
              <span className="font-medium">{alertLists.fever_patients.length}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Data quality issues:</span>
              <span className="font-medium">{alertLists.data_quality_issues.length}</span>
            </div>
          </div>
        )}

        {/* Submission Result */}
        {submissionResult && (
          <SubmissionResult 
            result={submissionResult} 
            onClose={() => dispatch(clearSubmissionResult())} 
          />
        )}
      </CardContent>

      <CardFooter className="flex gap-2">
        <Button
          className="flex-1"
          onClick={() => dispatch(submitAssessment(undefined))}
          disabled={isLoading || !hasData}
        >
          {isSubmitting ? (
            <>
              <Loader2Icon className="h-4 w-4 animate-spin mr-2" />
              Submitting...
            </>
          ) : (
            <>
              <SendIcon className="h-4 w-4 mr-2" />
              Submit
            </>
          )}
        </Button>
        <Button
          variant="outline"
          onClick={() => dispatch(runAndSubmit())}
          disabled={isLoading}
        >
          {isLoading ? (
            <Loader2Icon className="h-4 w-4 animate-spin" />
          ) : (
            "Run & Submit"
          )}
        </Button>
      </CardFooter>
    </Card>
  );
}

function SubmissionResult({ 
  result, 
  onClose 
}: { 
  result: NonNullable<import("@/lib/store/slices/assessmentSlice").SubmissionResult>;
  onClose: () => void;
}) {
  const isSuccess = result.success && result.results;
  const results = result.results;

  return (
    <div className={`relative p-4 rounded-lg border ${
      isSuccess 
        ? results?.status === "PASS" 
          ? "bg-green-500/10 border-green-500/20" 
          : "bg-yellow-500/10 border-yellow-500/20"
        : "bg-red-500/10 border-red-500/20"
    }`}>
      {/* Close Button */}
      <button
        onClick={onClose}
        className="absolute top-2 right-2 p-1 hover:bg-background/50 rounded"
      >
        <XIcon className="h-4 w-4 text-muted-foreground" />
      </button>

      {isSuccess && results ? (
        <div className="space-y-3">
          {/* Score Header */}
          <div className="flex items-center gap-3">
            {results.status === "PASS" ? (
              <CheckCircleIcon className="h-8 w-8 text-green-500" />
            ) : (
              <TrophyIcon className="h-8 w-8 text-yellow-500" />
            )}
            <div>
              <div className="text-2xl font-bold">{results.score.toFixed(1)}</div>
              <div className="text-sm text-muted-foreground">
                {results.percentage}% • {results.status}
              </div>
            </div>
            <Badge variant="outline" className="ml-auto">
              Attempt {results.attempt_number}/3
            </Badge>
          </div>

          {/* Breakdown */}
          <div className="space-y-2 text-sm">
            <ScoreBreakdown 
              label="High Risk" 
              data={results.breakdown.high_risk} 
            />
            <ScoreBreakdown 
              label="Fever" 
              data={results.breakdown.fever} 
            />
            <ScoreBreakdown 
              label="Data Quality" 
              data={results.breakdown.data_quality} 
            />
          </div>

          {/* Feedback */}
          {results.feedback && (
            <div className="space-y-2 pt-2 border-t">
              {results.feedback.strengths?.map((s: string, i: number) => (
                <p key={i} className="text-xs text-green-600">{s}</p>
              ))}
              {results.feedback.issues?.map((issue: string, i: number) => (
                <p key={i} className="text-xs text-yellow-600">{issue}</p>
              ))}
            </div>
          )}

          {/* Remaining Attempts */}
          {results.remaining_attempts > 0 && (
            <p className="text-xs text-muted-foreground">
              {results.remaining_attempts} attempt{results.remaining_attempts !== 1 ? "s" : ""} remaining
            </p>
          )}
        </div>
      ) : (
        <div className="flex items-center gap-2">
          <XCircleIcon className="h-5 w-5 text-red-500" />
          <span className="text-sm text-red-600">
            {result.error || "Submission failed"}
          </span>
        </div>
      )}
    </div>
  );
}

function ScoreBreakdown({ 
  label, 
  data 
}: { 
  label: string; 
  data: { score: number; max: number; correct: number; submitted: number; matches: number };
}) {
  const percentage = (data.score / data.max) * 100;
  
  return (
    <div className="flex items-center gap-2">
      <span className="w-24 text-muted-foreground">{label}:</span>
      <div className="flex-1 h-2 bg-muted rounded-full overflow-hidden">
        <div 
          className="h-full bg-primary rounded-full transition-all"
          style={{ width: `${percentage}%` }}
        />
      </div>
      <span className="w-16 text-right font-mono text-xs">
        {data.score}/{data.max}
      </span>
    </div>
  );
}
