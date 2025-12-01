"use client";
import { Button } from "@/app/components/ui/button"
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "../lib/apiFetch"; 

type User = {
  //id?: number;
  phone_number: string;  
  email: string;
  last_name: string;
  first_name: string;
  username: string;
  image?: string;  // Base64 image string from backend
  sexe?: string;  
};

export default function Profile() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        // Use relative path so deployment/proxy works; apiFetch handles refresh
        const data = await apiFetch("/api/profile/");
        setUser(data.data as User);  // Access the nested 'data' object
      } catch (error) {
        console.log("❌ Error loading profile:", error);
        // If apiFetch signals the user is not authenticated, redirect to signin
        if (error instanceof Error && error.message === "NOT_AUTHENTICATED") {
          router.push("/signin");
          return;
        }
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, [router]);

  if (loading) return <p>Chargement...</p>;
  if (!user) return <p>Non authentifié</p>;

  const handleLogout = async () => {
  try {
    await apiFetch("/api/deconnexion/", { method: "POST" });
    router.push("/signin");
  } catch (err) {
    console.error("Logout failed");
  }
};

  return (
    <div>
    <div className="absolute top-6 left-6">
    <Button onClick={handleLogout}>Déconnexion</Button>
    </div>
    <div className="max-w-lg mx-auto p-4 bg-white shadow rounded">
      <h1 className="text-2xl font-bold mb-4">Mon Profil</h1>

      {user.image && (
        <img
          src={user.image}
          alt="Profile Image"
          className="w-32 h-32 rounded-full mx-auto mb-4"
        />
      )}

      <p><strong>Email :</strong> {user.email}</p>
      <p><strong>Nom :</strong> {user.last_name}</p>
      <p><strong>Prénom :</strong> {user.first_name}</p>
      <p><strong>Nom d&apos;utilisateur :</strong> {user.username}</p>
      <p><strong>Numéro de téléphone :</strong> {user.phone_number}</p>
      {user.sexe && <p><strong>Sexe :</strong> {user.sexe}</p>}
      <Button onClick={() => router.push("/edit-profile")}>Modifier Profil</Button>
      {/* Bouton pour accéder au Dashboard */}
      <Button onClick={() => router.push("/dashboard")} className="mt-6 w-full">
        Accéder au Tableau de Bord
      </Button>
    </div>
    </div>
    
  );
}