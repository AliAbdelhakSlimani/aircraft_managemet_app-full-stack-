'use client'

import { useState } from "react"
import { Button } from "@/app/components/ui/button"
import { Input } from "@/app/components/ui/input"
import { Label } from "@/app/components/ui/label"
import { useRouter } from "next/navigation"
import { apiFetch } from "../lib/apiFetch"

export const SigninForm = () => {
  const router = useRouter()
  const [formData, setFormData] = useState({
    email: "",
    password: "",
  })

  const [error, setError] = useState("")
  const [success, setSuccess] = useState("")

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { id, value } = e.target
    setFormData((prev) => ({ ...prev, [id]: value }))
  }

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    try {
      const response = await apiFetch("/api/token/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(formData),
      });

      setSuccess("Connexion réussie !");

      // Notification système (seulement en Electron)
      if (window.electronAPI) {
        await window.electronAPI.showNotification({
          title: "Connexion réussie",
          body: `Bienvenue ${formData.email} !`,
        });
      }

      setTimeout(() => {
        router.push("/profile");
      }, 1200);
    } catch (err: any) {
      setError(err.message || "Email ou mot de passe incorrect.");
    }
  }

  return (
    <form
      onSubmit={onSubmit}
      className="space-y-6 w-[400px] bg-white shadow-lg rounded-xl p-6 border"
    >
      <h2 className="text-2xl font-semibold text-center mb-4">Sign In</h2>

      {success && <p className="text-green-600 text-center">{success}</p>}
      {error && <p className="text-red-600 text-center">{error}</p>}

      <div className="flex flex-col">
        <Label htmlFor="email">Email</Label>
        <Input
          id="email"
          type="email"
          placeholder="you@example.com"
          value={formData.email}
          onChange={handleChange}
          required
        />
      </div>

      <div className="flex flex-col">
        <Label htmlFor="password">Password</Label>
        <Input
          id="password"
          type="password"
          placeholder="••••••••"
          value={formData.password}
          onChange={handleChange}
          required
        />
      </div>

      <div className="pt-4">
        <Button type="submit" className="w-full">
          Sign In
        </Button>
      </div>

      <p className="text-sm text-center text-gray-600">
        Don’t have an account?{" "}
        <a href="/signup" className="text-blue-600 hover:underline">
          Sign up here
        </a>
      </p>
    </form>
  )
}