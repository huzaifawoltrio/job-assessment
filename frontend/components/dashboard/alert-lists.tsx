"use client";

/**
 * Alert Lists Component
 * Displays the three categorized patient lists
 */
import { useState } from "react";
import { useAppSelector } from "@/lib/store/hooks";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { 
  AlertTriangleIcon, 
  ThermometerIcon, 
  AlertCircleIcon,
  ChevronDownIcon,
  ChevronUpIcon,
  Loader2Icon
} from "lucide-react";

type ListType = "high_risk" | "fever" | "data_quality";

export function AlertLists() {
  const { alertLists, isRunningAssessment } = useAppSelector((state) => state.assessment);
  const [expandedList, setExpandedList] = useState<ListType | null>("high_risk");

  const lists = [
    {
      id: "high_risk" as ListType,
      title: "High-Risk Patients",
      description: "Total score ≥ 4",
      icon: AlertTriangleIcon,
      color: "text-red-500",
      bgColor: "bg-red-500/10",
      borderColor: "border-red-500/20",
      patients: alertLists.high_risk_patients,
    },
    {
      id: "fever" as ListType,
      title: "Fever Patients",
      description: "Temperature ≥ 99.6°F",
      icon: ThermometerIcon,
      color: "text-orange-500",
      bgColor: "bg-orange-500/10",
      borderColor: "border-orange-500/20",
      patients: alertLists.fever_patients,
    },
    {
      id: "data_quality" as ListType,
      title: "Data Quality Issues",
      description: "Invalid or missing data",
      icon: AlertCircleIcon,
      color: "text-yellow-500",
      bgColor: "bg-yellow-500/10",
      borderColor: "border-yellow-500/20",
      patients: alertLists.data_quality_issues,
    },
  ];

  const toggleList = (listId: ListType) => {
    setExpandedList(expandedList === listId ? null : listId);
  };

  if (isRunningAssessment) {
    return (
      <Card>
        <CardContent className="py-8">
          <div className="flex items-center justify-center">
            <Loader2Icon className="h-6 w-6 animate-spin text-primary" />
            <span className="ml-2 text-muted-foreground">Generating alerts...</span>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Alert Lists</CardTitle>
        <CardDescription>Patients categorized by risk factors</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3">
        {lists.map((list) => (
          <div
            key={list.id}
            className={`border rounded-lg overflow-hidden ${list.borderColor}`}
          >
            {/* Header - Clickable */}
            <button
              onClick={() => toggleList(list.id)}
              className={`w-full flex items-center justify-between p-3 ${list.bgColor} hover:opacity-90 transition-opacity`}
            >
              <div className="flex items-center gap-2">
                <list.icon className={`h-4 w-4 ${list.color}`} />
                <span className="font-medium text-sm">{list.title}</span>
                <Badge variant="secondary" className="ml-1">
                  {list.patients.length}
                </Badge>
              </div>
              {expandedList === list.id ? (
                <ChevronUpIcon className="h-4 w-4 text-muted-foreground" />
              ) : (
                <ChevronDownIcon className="h-4 w-4 text-muted-foreground" />
              )}
            </button>

            {/* Expanded Content */}
            {expandedList === list.id && (
              <div className="p-3 bg-background">
                <p className="text-xs text-muted-foreground mb-2">{list.description}</p>
                {list.patients.length === 0 ? (
                  <p className="text-sm text-muted-foreground italic">No patients in this category</p>
                ) : (
                  <div className="flex flex-wrap gap-1">
                    {list.patients.map((patientId) => (
                      <Badge key={patientId} variant="outline" className="font-mono text-xs">
                        {patientId}
                      </Badge>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
