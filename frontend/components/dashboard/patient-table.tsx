"use client";

/**
 * Patient Table Component
 * Displays all patients with their risk scores and details
 */
import { useState } from "react";
import { useAppSelector } from "@/lib/store/hooks";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { 
  SearchIcon, 
  Loader2Icon,
  ArrowUpDownIcon,
  AlertTriangleIcon,
  ThermometerIcon,
  AlertCircleIcon
} from "lucide-react";
import type { PatientRisk } from "@/lib/store/slices/assessmentSlice";

type SortField = "patient_id" | "total_score" | "bp_score" | "temp_score" | "age_score";
type SortDirection = "asc" | "desc";

export function PatientTable() {
  const { patients, isRunningAssessment } = useAppSelector((state) => state.assessment);
  const [search, setSearch] = useState("");
  const [sortField, setSortField] = useState<SortField>("patient_id");
  const [sortDirection, setSortDirection] = useState<SortDirection>("asc");

  // Filter patients by search
  const filteredPatients = patients.filter((patient) =>
    patient.patient_id.toLowerCase().includes(search.toLowerCase())
  );

  // Sort patients
  const sortedPatients = [...filteredPatients].sort((a, b) => {
    const aValue = a[sortField];
    const bValue = b[sortField];
    
    if (typeof aValue === "string" && typeof bValue === "string") {
      return sortDirection === "asc" 
        ? aValue.localeCompare(bValue)
        : bValue.localeCompare(aValue);
    }
    
    return sortDirection === "asc" 
      ? (aValue as number) - (bValue as number)
      : (bValue as number) - (aValue as number);
  });

  const handleSort = (field: SortField) => {
    if (sortField === field) {
      setSortDirection(sortDirection === "asc" ? "desc" : "asc");
    } else {
      setSortField(field);
      setSortDirection("asc");
    }
  };

  const getRiskBadge = (score: number) => {
    if (score >= 6) return <Badge variant="destructive">Critical</Badge>;
    if (score >= 4) return <Badge className="bg-orange-500 hover:bg-orange-600">High</Badge>;
    if (score >= 3) return <Badge className="bg-yellow-500 hover:bg-yellow-600 text-black">Medium</Badge>;
    return <Badge variant="secondary">Low</Badge>;
  };

  const SortButton = ({ field, label }: { field: SortField; label: string }) => (
    <button
      onClick={() => handleSort(field)}
      className="flex items-center gap-1 hover:text-foreground transition-colors"
    >
      {label}
      <ArrowUpDownIcon className="h-3 w-3" />
    </button>
  );

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <CardTitle>Patient Risk Scores</CardTitle>
            <CardDescription>
              {filteredPatients.length} of {patients.length} patients
            </CardDescription>
          </div>
          <div className="relative w-full sm:w-64">
            <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search patients..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9"
            />
          </div>
        </div>
      </CardHeader>
      <CardContent>
        {isRunningAssessment ? (
          <div className="flex items-center justify-center py-12">
            <Loader2Icon className="h-8 w-8 animate-spin text-primary" />
            <span className="ml-3 text-muted-foreground">Loading patients...</span>
          </div>
        ) : sortedPatients.length === 0 ? (
          <div className="text-center py-12 text-muted-foreground">
            {search ? "No patients match your search" : "No patient data available"}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b text-left text-sm text-muted-foreground">
                  <th className="pb-3 pr-4">
                    <SortButton field="patient_id" label="Patient ID" />
                  </th>
                  <th className="pb-3 pr-4">
                    <SortButton field="total_score" label="Total Score" />
                  </th>
                  <th className="pb-3 pr-4">
                    <SortButton field="bp_score" label="BP" />
                  </th>
                  <th className="pb-3 pr-4">
                    <SortButton field="temp_score" label="Temp" />
                  </th>
                  <th className="pb-3 pr-4">
                    <SortButton field="age_score" label="Age" />
                  </th>
                  <th className="pb-3 pr-4">Raw Data</th>
                  <th className="pb-3">Flags</th>
                </tr>
              </thead>
              <tbody>
                {sortedPatients.map((patient) => (
                  <PatientRow key={patient.patient_id} patient={patient} getRiskBadge={getRiskBadge} />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function PatientRow({ 
  patient, 
  getRiskBadge 
}: { 
  patient: PatientRisk; 
  getRiskBadge: (score: number) => React.ReactNode;
}) {
  return (
    <tr className="border-b last:border-0 hover:bg-muted/50 transition-colors">
      <td className="py-3 pr-4 font-mono text-sm">{patient.patient_id}</td>
      <td className="py-3 pr-4">
        <div className="flex items-center gap-2">
          <span className="font-semibold">{patient.total_score}</span>
          {getRiskBadge(patient.total_score)}
        </div>
      </td>
      <td className="py-3 pr-4">
        <ScoreCell score={patient.bp_score} max={4} />
      </td>
      <td className="py-3 pr-4">
        <ScoreCell score={patient.temp_score} max={2} />
      </td>
      <td className="py-3 pr-4">
        <ScoreCell score={patient.age_score} max={2} />
      </td>
      <td className="py-3 pr-4 text-xs text-muted-foreground font-mono">
        <div>BP: {patient.raw_data.blood_pressure ?? "N/A"}</div>
        <div>Temp: {patient.raw_data.temperature ?? "N/A"}</div>
        <div>Age: {patient.raw_data.age ?? "N/A"}</div>
      </td>
      <td className="py-3">
        <div className="flex gap-1">
          {patient.total_score >= 4 && (
            <span title="High Risk">
              <AlertTriangleIcon className="h-4 w-4 text-red-500" />
            </span>
          )}
          {patient.has_fever && (
            <span title="Fever">
              <ThermometerIcon className="h-4 w-4 text-orange-500" />
            </span>
          )}
          {patient.has_data_quality_issue && (
            <span title="Data Quality Issue">
              <AlertCircleIcon className="h-4 w-4 text-yellow-500" />
            </span>
          )}
        </div>
      </td>
    </tr>
  );
}

function ScoreCell({ score, max }: { score: number; max: number }) {
  const percentage = (score / max) * 100;
  
  return (
    <div className="flex items-center gap-2">
      <span className="w-4 text-center">{score}</span>
      <div className="w-12 h-2 bg-muted rounded-full overflow-hidden">
        <div 
          className="h-full bg-primary rounded-full transition-all"
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
}
