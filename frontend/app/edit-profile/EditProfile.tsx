"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "../lib/apiFetch"; 
import { Button } from "@/app/components/ui/button";
import { Input } from "@/app/components/ui/input";
import { Label } from "@/app/components/ui/label";
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from "@/app/components/ui/select";
//import { div } from "framer-motion/client";

type User = {
  id?: number;
  phone_number: string;
  email: string;
  last_name: string;
  first_name: string;
  username: string;
  image?: string;  // Base64 from backend
  sexe?: string;
};

export const EditProfile= () =>  {
  const [user, setUser] = useState<User | null>(null);
  const [formData, setFormData] = useState({
    username: "",
    first_name: "",
    last_name: "",
    email: "",
    phone_number: "",
    sexe: "",
    password: "",  // Old password
    new_password: "",  // New password
    image: null as File | null,
  });
  const [currentImage, setCurrentImage] = useState<string | null>(null);  // For displaying existing image
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [success, setSuccess] = useState("");
  const [error, setError] = useState("");
  const router = useRouter();

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const data = await apiFetch("/api/profile/");
        const userData = data.data as User;
        setUser(userData);
        setFormData({
          username: userData.username || "",
          first_name: userData.first_name || "",
          last_name: userData.last_name || "",
          email: userData.email || "",
          phone_number: userData.phone_number || "",
          sexe: userData.sexe || "",
          password: "",
          new_password: "",
          image: null,
        });
        setCurrentImage(userData.image || null);  // Base64 for preview
      } catch (err) {
        console.error("Error fetching profile:", err);
        setError("Failed to load profile data.");
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, []);

  const handleLogout = async () => {
  try {
    await apiFetch("/api/deconnexion/", { method: "POST" });
    router.push("/signin");
  } catch (err) {
    console.error("Logout failed");
  }
};

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { id, value } = e.target;
    setFormData((prev) => ({ ...prev, [id]: value }));
  };

  const handleSelectChange = (value: string) => {
    setFormData((prev) => ({ ...prev, sexe: value }));
  };

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files ? e.target.files[0] : null;
    setFormData((prev) => ({ ...prev, image: file }));
    if (file) {
      setCurrentImage(URL.createObjectURL(file));  // Preview new image
    }
  };

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError("");
    setSuccess("");

    const payload = new FormData();
    if (formData.username && formData.username !== user?.username) payload.append("username", formData.username);
    if (formData.first_name && formData.first_name !== user?.first_name) payload.append("first_name", formData.first_name);
    if (formData.last_name && formData.last_name !== user?.last_name) payload.append("last_name", formData.last_name);
    if (formData.email && formData.email !== user?.email) payload.append("email", formData.email);
    if (formData.phone_number && formData.phone_number !== user?.phone_number) payload.append("phone_number", formData.phone_number);
    if (formData.sexe && formData.sexe !== user?.sexe) payload.append("sexe", formData.sexe);
    if (formData.password) payload.append("password", formData.password);
    if (formData.new_password) payload.append("new_password", formData.new_password);
    if (formData.image) payload.append("image", formData.image);

    // If no changes, early return
    if (payload.entries().next().done) {
      setSuccess("No changes to update.");
      setSubmitting(false);
      return;
    }

    try {
      const response = await apiFetch("/api/modifier_user/", {
        method: "PATCH",
        body: payload,
      });
      setSuccess("Profile updated successfully!");
      // Nouveau : Notification si en mode Electron
    if (window.electronAPI) {
      await window.electronAPI.showNotification({
        title: "Profil Mis à Jour",
        body: "Vos modifications ont été enregistrées avec succès !",
      });
    }
      setTimeout(() => {
        router.push("/profile");
      }, 1500);
    } catch (err: any) {
      setError(err.message || "Failed to update profile.");
    } finally {
      setSubmitting(false);
    }
  };
  const handleCancel = () => {
    router.push("/profile");
  };
  

  if (loading) return <p>Chargement...</p>;
  if (!user) return <p>Non authentifié</p>;


  
  return (
    <div>
    <div className="absolute top-6 left-6">
    <Button onClick={handleLogout}>Déconnexion</Button>
    </div>
    <form onSubmit={onSubmit} className="space-y-6 w-[400px] bg-white shadow-lg rounded-xl p-6 border mx-auto">
      <h2 className="text-2xl font-semibold text-center mb-4">Modifier Profil</h2>

      {currentImage && (
        <div className="flex justify-center mb-4">
          <img src={currentImage} alt="Current Profile" className="w-32 h-32 rounded-full" />
        </div>
      )}

      {/* Username */}
      <div className="flex flex-col">
        <Label htmlFor="username">Nom d&apos;utilisateur</Label>
        <Input id="username" type="text" value={formData.username} onChange={handleChange} />
      </div>

      {/* First & Last Name */}
      <div className="flex space-x-4">
        <div className="flex flex-col w-1/2">
          <Label htmlFor="first_name">Prénom</Label>
          <Input id="first_name" type="text" value={formData.first_name} onChange={handleChange} />
        </div>
        <div className="flex flex-col w-1/2">
          <Label htmlFor="last_name">Nom</Label>
          <Input id="last_name" type="text" value={formData.last_name} onChange={handleChange} />
        </div>
      </div>

      {/* Email */}
      <div className="flex flex-col">
        <Label htmlFor="email">Email</Label>
        <Input id="email" type="email" value={formData.email} onChange={handleChange} />
      </div>

      {/* Phone */}
      <div className="flex flex-col">
        <Label htmlFor="phone_number">Numéro de téléphone</Label>
        <Input id="phone_number" type="tel" value={formData.phone_number} onChange={handleChange} />
      </div>

      {/* Gender */}
      <div className="flex flex-col">
        <Label htmlFor="sexe">Sexe</Label>
        <Select onValueChange={handleSelectChange} value={formData.sexe}>
          <SelectTrigger id="sexe" className="w-full">
            <SelectValue placeholder="Sélectionnez votre sexe" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="male">Homme</SelectItem>
            <SelectItem value="female">Femme</SelectItem>
            <SelectItem value="other">Autre</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Image */}
      <div className="flex flex-col">
        <Label htmlFor="image">Image de Profil (Nouvelle)</Label>
        <Input id="image" type="file" accept="image/*" onChange={handleImageChange} />
      </div>

      {/* Password */}
      <div className="flex flex-col">
        <Label htmlFor="password">Ancien Mot de Passe (pour changer)</Label>
        <Input id="password" type="password" value={formData.password} onChange={handleChange} />
      </div>
      <div className="flex flex-col">
        <Label htmlFor="new_password">Nouveau Mot de Passe</Label>
        <Input id="new_password" type="password" value={formData.new_password} onChange={handleChange} />
      </div>

      {/* Messages */}
      {error && <p className="text-red-500 text-center">{error}</p>}
      {success && <p className="text-green-500 text-center">{success}</p>}

      {/* Submit and Cancel */}
      <div className="flex space-x-1">
        <Button type="submit" className="w-1/2" disabled={submitting}>
          {submitting ? "Mise à jour..." : "Mettre à Jour"}
        </Button>
        <Button type="button" className="w-1/2" variant="outline" onClick={handleCancel}>
          Annuler
        </Button>
      </div>
    </form>
    </div>
  );
}
