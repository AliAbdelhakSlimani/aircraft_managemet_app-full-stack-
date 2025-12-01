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
import { Plane, MapPin, Users, Package } from "lucide-react";

type CrewMember = {
  nom: string;
  prenom: string;
  role: string;
};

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

type DashboardData = {
  scheduled_flights: Flight[];
};

// 🟩 Status Color Mapping
const statusColors: Record<string, string> = {
  SCHED: "bg-blue-100 text-blue-700",
  BOARD: "bg-yellow-100 text-yellow-700",
  INFLT: "bg-green-100 text-green-700",
  DELAY: "bg-orange-100 text-orange-700",
  CANC: "bg-red-100 text-red-700",
  ARRVD: "bg-gray-100 text-gray-600",
};

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const router = useRouter();

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const response = await apiFetch("/api/dashboard/");
        setData(response as DashboardData);
      } catch (err: any) {
        setError(err.message || "Failed to load dashboard data.");
        if (err.message === "NOT_AUTHENTICATED") {
          router.push("/signin");
        }
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, [router]);

  if (loading) return <p className="p-4">Chargement...</p>;
  if (error) return <p className="text-red-500 p-4">{error}</p>;
  if (!data || !data.scheduled_flights.length)
    return <p className="p-4">Aucun vol programmé trouvé.</p>;

  return (
    <div className="max-w-7xl mx-auto p-6">
      {/* Title */}
      <div className="flex items-center mb-6">
        <Plane className="w-8 h-8 text-blue-600 mr-3" />
        <h1 className="text-3xl font-bold">Dashboard — Vols Programmés</h1>
      </div>

      <div className="bg-white shadow-lg rounded-xl p-6 border">
        <Table>
          {/* HEADER */}
          <TableHeader className="bg-gray-50 sticky top-0 z-20">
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
            {data.scheduled_flights.map((flight, index) => {
              const cargo =
                flight.max_cargo_weight ??
                flight.max_cargo_wieght ??
                "N/A";

              return (
                <TableRow
                  key={flight.flight_number}
                  className={`hover:bg-blue-50 transition ${
                    index % 2 === 0 ? "bg-white" : "bg-gray-50"
                  }`}
                >
                  {/* Flight Number */}
                  <TableCell className="font-semibold text-blue-700">
                    {flight.flight_number}
                  </TableCell>

                  {/* Departure */}
                  <TableCell>
                    <div className="flex flex-col">
                      <div className="flex items-center">
                        <MapPin className="w-4 h-4 mr-1 text-gray-500" />
                        <span className="font-medium">
                          {flight.departure_airport}
                        </span>
                      </div>
                      <span className="text-sm text-gray-600">
                        {new Date(flight.departure_time).toLocaleString()}
                      </span>
                    </div>
                  </TableCell>

                  {/* Arrival */}
                  <TableCell>
                    <div className="flex flex-col">
                      <div className="flex items-center">
                        <MapPin className="w-4 h-4 mr-1 text-gray-500" />
                        <span className="font-medium">
                          {flight.arrival_airport}
                        </span>
                      </div>
                      <span className="text-sm text-gray-600">
                        {new Date(flight.arrival_time).toLocaleString()}
                      </span>
                    </div>
                  </TableCell>

                  {/* Status */}
                  <TableCell>
                    <Badge
                      className={`px-2 py-1 rounded-lg shadow-sm ${
                        statusColors[flight.status] || "bg-gray-100 text-gray-700"
                      }`}
                    >
                      {flight.status}
                    </Badge>
                  </TableCell>

                  {/* Crew */}
                  <TableCell>
                    {Array.isArray(flight.crew_members) &&
                    flight.crew_members.length > 0 ? (
                      <div className="flex flex-col gap-1">
                        {flight.crew_members.map((crew: any, idx) =>
                          typeof crew === "object" ? (
                            <div
                              key={idx}
                              className="flex items-center gap-2 text-sm"
                            >
                              <div className="w-7 h-7 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center font-semibold">
                                {crew.prenom[0]}
                                {crew.nom[0]}
                              </div>
                              {crew.prenom} {crew.nom}
                              <span className="text-gray-500">
                                ({crew.role})
                              </span>
                            </div>
                          ) : (
                            <p key={idx}>{crew}</p>
                          )
                        )}
                      </div>
                    ) : (
                      <span className="text-sm text-gray-500">
                        Aucun équipage
                      </span>
                    )}
                  </TableCell>

                  {/* Max Passengers */}
                  <TableCell>
                    <div className="flex items-center gap-2">
                      <Users className="w-4 h-4 text-gray-500" />
                      {flight.max_passengers ?? "N/A"}
                    </div>
                  </TableCell>

                  {/* Cargo */}
                  <TableCell>
                    <div className="flex items-center gap-2">
                      <Package className="w-4 h-4 text-gray-500" />
                      {cargo}
                    </div>
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}
