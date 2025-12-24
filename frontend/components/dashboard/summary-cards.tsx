"use client";

/**
 * Summary Cards Component
 * Displays key metrics from the assessment
 */
import { useAppSelector } from "@/lib/store/hooks";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { 
  UsersIcon, 
  AlertTriangleIcon, 
  ThermometerIcon, 
  AlertCircleIcon,
  Loader2Icon 
} from "lucide-react";

export function SummaryCards() {
  const { summary, isRunningAssessment } = useAppSelector((state) => state.assessment);

  const cards = [
    {
      title: "Total Patients",
      value: summary?.total_patients ?? 0,
      icon: UsersIcon,
      color: "text-blue-500",
      bgColor: "bg-blue-500/10",
    },
    {
      title: "High Risk",
      value: summary?.high_risk_count ?? 0,
      icon: AlertTriangleIcon,
      color: "text-red-500",
      bgColor: "bg-red-500/10",
      description: "Score ≥ 4",
    },
    {
      title: "Fever Patients",
      value: summary?.fever_count ?? 0,
      icon: ThermometerIcon,
      color: "text-orange-500",
      bgColor: "bg-orange-500/10",
      description: "Temp ≥ 99.6°F",
    },
    {
      title: "Data Quality Issues",
      value: summary?.data_quality_count ?? 0,
      icon: AlertCircleIcon,
      color: "text-yellow-500",
      bgColor: "bg-yellow-500/10",
      description: "Invalid/missing data",
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card) => (
        <Card key={card.title}>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {card.title}
            </CardTitle>
            <div className={`p-2 rounded-lg ${card.bgColor}`}>
              <card.icon className={`h-4 w-4 ${card.color}`} />
            </div>
          </CardHeader>
          <CardContent>
            {isRunningAssessment ? (
              <Loader2Icon className="h-6 w-6 animate-spin text-muted-foreground" />
            ) : (
              <>
                <div className="text-3xl font-bold">{card.value}</div>
                {card.description && (
                  <p className="text-xs text-muted-foreground mt-1">
                    {card.description}
                  </p>
                )}
              </>
            )}
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
