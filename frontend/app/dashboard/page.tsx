"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "../lib/apiFetch";

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/app/components/ui/table";
import { Badge } from "@/app/components/ui/badge";
import { Button } from "@/app/components/ui/button";
import { Plane, MapPin, Users, Package } from "lucide-react";

/* ─────────────────────────── Types ─────────────────────────── */
type CrewMember = { nom: string; prenom: string; role: string };
type Flight = {
  flight_number: string;
  departure_airport: string;
  arrival_airport: string;
  departure_time: string;
  arrival_time: string;
  duration_hours: number;
  distance_km: number;
  altitude_max: number;
  status: string;
  crew_members: CrewMember[] | string[];
  max_passengers: number | null;
  max_cargo_weight?: number | null;
  max_cargo_wieght?: number | null;
};
type DashboardData = { scheduled_flights: Flight[] };

const statusColors: Record<string, string> = {
  SCHED: "bg-blue-100 text-blue-700",
  BOARD: "bg-yellow-100 text-yellow-700",
  INFLT: "bg-green-100 text-green-700",
  DELAY: "bg-orange-100 text-orange-700",
  CANC: "bg-red-100 text-red-700",
  ARRVD: "bg-gray-100 text-gray-600",
};

/* ─────────────────────────── Component ─────────────────────────── */
export default function Dashboard() {
  const router = useRouter();

  // États
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [fileContent, setFileContent] = useState("");
  const [fileError, setFileError] = useState("");
  const [selectedFileName, setSelectedFileName] = useState("");
  const [importResult, setImportResult] = useState<any>(null);
  const [importing, setImporting] = useState(false);  // ← Loader pour import

  // Détection Electron
  const [isElectron, setIsElectron] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    if (typeof window !== "undefined" && window.electronAPI) {
      setIsElectron(true);
    }
  }, []);

  const fetchDashboard = async () => {
    setLoading(true);
    try {
      const response = await apiFetch("/api/dashboard/");
      setData(response as DashboardData);
    } catch (err: any) {
      setError(err.message || "Impossible de charger les données.");
      if (err.message === "NOT_AUTHENTICATED") router.push("/signin");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboard();
  }, [router]);

  /* ─────────────────────── IMPORT FICHIER ─────────────────────── */
  const handleImportFile = async () => {
    setFileContent("");
    setFileError("");
    setSelectedFileName("");
    setImportResult(null);
    setImporting(true);

    if (!window.electronAPI) {
      setFileError("Fonctionnalité disponible uniquement en version desktop");
      setImporting(false);
      return;
    }

    try {
      const dialogResult = await window.electronAPI.openFileDialog();
      if (dialogResult.canceled || !dialogResult.filePath) {
        setFileError("Aucun fichier sélectionné");
        return;
      }

      setSelectedFileName(dialogResult.fileName ?? "Fichier inconnu");

      const readResult = await window.electronAPI.readFile(dialogResult.filePath);
      if (!readResult.success || !readResult.content) {
        setFileError(readResult.error ?? "Impossible de lire le fichier");
        return;
      }

      setFileContent(readResult.content);

      const response = await apiFetch("/api/import-full/", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",  // LIGNE MAGIQUE
  },
  body: JSON.stringify({
    content: readResult.content,
    filename: dialogResult.fileName || "import.csv",
  }),
});
      setImportResult(response);

      if (response.success) {
        await fetchDashboard();  // ← Refresh auto après succès
      }
    } catch (err: any) {
      setFileError("Erreur lors de l’import : " + err.message);
      console.error(err);
    } finally {
      setImporting(false);
    }
  };

  const handleReturnToProfile = () => router.push("/profile");

  if (!mounted) return loading ? <p className="p-8 text-center">Chargement...</p> : null;
  if (loading) return <p className="p-8 text-center">Chargement...</p>;
  if (error) return <p className="p-8 text-red-500 text-center">{error}</p>;
  if (!data || data.scheduled_flights.length === 0)
    return <p className="p-8 text-center">Aucun vol programmé.</p>;

  return (
    <div className="max-w-7xl mx-auto p-6 space-y-8">
      <div className="flex items-center gap-4">
        <Plane className="w-10 h-10 text-blue-600" />
        <h1 className="text-4xl font-bold">Dashboard — Vols Programmés</h1>
      </div>

      {/* Tableau */}
      <div className="bg-white shadow-xl rounded-2xl overflow-hidden border">
        <Table>
          <TableHeader className="bg-gray-50">
            <TableRow>
              <TableHead className="font-bold">Vol</TableHead>
              <TableHead className="font-bold">Départ</TableHead>
              <TableHead className="font-bold">Arrivée</TableHead>
              <TableHead className="font-bold">Statut</TableHead>
              <TableHead className="font-bold">Équipage</TableHead>
              <TableHead className="font-bold">Places Max</TableHead>
              <TableHead className="font-bold">Cargo Max</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {data.scheduled_flights.map((flight, i) => {
              const cargo = flight.max_cargo_weight ?? flight.max_cargo_wieght ?? "N/A";
              return (
                <TableRow key={flight.flight_number} className={i % 2 === 0 ? "bg-gray-50" : ""}>
                  <TableCell className="font-semibold text-indigo-700">{flight.flight_number}</TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2"><MapPin className="w-4 h-4" />{flight.departure_airport}</div>
                    <div className="text-sm text-gray-600">{new Date(flight.departure_time).toLocaleString()}</div>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2"><MapPin className="w-4 h-4" />{flight.arrival_airport}</div>
                    <div className="text-sm text-gray-600">{new Date(flight.arrival_time).toLocaleString()}</div>
                  </TableCell>
                  <TableCell>
                    <Badge className={statusColors[flight.status] || "bg-gray-100"}>{flight.status}</Badge>
                  </TableCell>
                  <TableCell>
                    {Array.isArray(flight.crew_members) && flight.crew_members.length > 0 ? (
                      <div className="space-y-1">
                        {flight.crew_members.map((c: any, idx) =>
                          typeof c === "object" ? (
                            <div key={idx} className="flex items-center gap-2 text-sm">
                              <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center text-xs font-bold">
                                {c.prenom[0]}{c.nom[0]}
                              </div>
                              {c.prenom} {c.nom} <span className="text-gray-500">({c.role})</span>
                            </div>
                          ) : null
                        )}
                      </div>
                    ) : "Aucun équipage"}
                  </TableCell>
                  <TableCell><Users className="w-4 h-4 inline mr-2" />{flight.max_passengers ?? "N/A"}</TableCell>
                  <TableCell><Package className="w-4 h-4 inline mr-2" />{cargo}</TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </div>

      {/* Import fichier - uniquement Electron */}
      {isElectron && (
        <div className="border-2 border-dashed border-indigo-300 rounded-xl p-8 text-center bg-indigo-50">
          <h3 className="text-xl font-semibold mb-4">
            Importer un fichier local (CSV de vols)
          </h3>
          <Button 
            onClick={handleImportFile} 
            size="lg" 
            className="bg-indigo-600 hover:bg-indigo-700"
            disabled={importing}
          >
            <Package className="w-5 h-5 mr-2" />
            {importing ? "Import en cours..." : "Sélectionner un fichier sur mon ordinateur"}
          </Button>

          {selectedFileName && (
            <p className="mt-4 text-sm text-green-700 font-medium">
              Fichier sélectionné : <strong>{selectedFileName}</strong>
            </p>
          )}
        </div>
      )}

      {/* Résultat import */}
      {importResult && (
        <div className={`p-6 rounded-lg border ${importResult.success ? "bg-green-50 border-green-300" : "bg-red-50 border-red-300"}`}>
          <h3 className="font-bold mb-2">
            {importResult.success ? "Import réussi !" : "Échec de l’import"}
          </h3>
          <p className="text-sm">{importResult.message}</p>
          {importResult.errors?.length > 0 && (
            <details className="mt-3 text-sm">
              <summary className="cursor-pointer font-medium">Voir les erreurs ({importResult.errors.length})</summary>
              <ul className="mt-2 list-disc list-inside text-red-700">
                {importResult.errors.map((e: string, i: number) => <li key={i}>{e}</li>)}
              </ul>
            </details>
          )}
          <p className="text-sm">{importResult.message}</p>
{importResult.details && (
  <ul className="mt-2 text-sm">
    <li>Avions créés : {importResult.details.aircraft}</li>
    <li>Équipage : {importResult.details.crew}</li>
    <li>Certifications : {importResult.details.certifications}</li>
    <li>Vols : {importResult.details.flights}</li>
    <li>Affectations : {importResult.details.assignments}</li>
    <li>Certifs équipage : {importResult.details.crew_certs}</li>
  </ul>
)}
{importResult.details.errors?.length > 0 && (
  <details className="mt-3 text-sm">
    <summary className="cursor-pointer font-medium">Erreurs ({importResult.details.errors.length})</summary>
    <ul className="mt-2 list-disc list-inside text-red-700">
      {importResult.details.errors.map((e: string, i: number) => <li key={i}>{e}</li>)}
    </ul>
  </details>
)}
        </div>
      )}

      {/* Contenu fichier (optionnel, limite à 1000 chars pour UX) */}
      {fileContent && (
        <div className="p-6 bg-green-50 border border-green-300 rounded-lg">
          <h3 className="font-bold text-green-800 mb-3">Contenu du fichier importé (aperçu) :</h3>
          <pre className="text-sm bg-white p-4 rounded border overflow-auto max-h-96">
            {fileContent.slice(0, 1000) + (fileContent.length > 1000 ? "..." : "")}
          </pre>
        </div>
      )}

      {fileError && (
        <p className="text-red-600 text-center font-medium bg-red-50 p-4 rounded-lg">
          {fileError}
        </p>
      )}

      <Button onClick={handleReturnToProfile} variant="outline" size="lg" className="w-full">
        Retour au Profil
      </Button>
    </div>
  );
}