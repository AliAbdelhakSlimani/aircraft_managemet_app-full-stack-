'use client'
import { Button } from "@/app/components/ui/button"
import { Input } from "@/app/components/ui/input"
import { Label } from "@/app/components/ui/label"
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from "@/app/components/ui/select"
import { useState } from "react"
import { registerUser } from "@/app/api/auth/auth"
import { useRouter } from "next/navigation"

export const Form = () => {
  const router = useRouter()
  const [formData, setFormData] = useState({
    username: "", // Set default username
    firstName: "",
    lastName: "",
    email: "",
    password: "",
    phone: "",
    gender: "",
    image: null as File | null,
  })
  const [success, setSuccess] = useState("")
  const [errors, setErrors] = useState<{ [key: string]: string[] }>({})
  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { id, value } = e.target
    setFormData((prev) => ({ ...prev, [id]: value }))
  }

  const handleSelectChange = (value: string) => {
    setFormData((prev) => ({ ...prev, gender: value }))
  }

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files ? e.target.files[0] : null
    setFormData((prev) => ({ ...prev, image: file }))
  }

  const onSubmit = async (e: React.FormEvent) => {
  e.preventDefault() // prevent page refresh
  try {
    const result = await registerUser(formData)
    // Si l'API retourne une erreur (status 400)
      if (result && result.status === 400) {
        setErrors(result) 
        console.error("Signup failed:", result) 
        return
      }
    console.log("Signup successful:", result)
    // Notification système (seulement en Electron)
      if (window.electronAPI) {
        await window.electronAPI.showNotification({
          title: "Inscription réussie",
          body: `Bienvenue ${formData.username} !`,
        });
      }
    // Succès
    setErrors({})
      setSuccess("Account created successfully! Redirecting...")
      setTimeout(() => {
        router.push("/signin")
      }, 1500)

  } catch (error) {
    console.error("Signup failed:", error)
    setErrors({ general: [error instanceof Error ? error.message : "An unexpected error occurred."] })
  }
}

  return (
    <form onSubmit={onSubmit} className="space-y-6 w-[400px] bg-white shadow-lg rounded-xl p-6 border">
      <h2 className="text-2xl font-semibold text-center mb-4">Sign Up</h2>

      {/* First & Last Name */}
      <div className="flex space-x-4">
        <div className="flex flex-col w-1/2">
          <Label htmlFor="firstName">First Name</Label>
          <Input id="firstName" type="text" required placeholder="Aziz" value={formData.firstName} onChange={handleChange} />
        </div>
        <div className="flex flex-col w-1/2">
          <Label htmlFor="lastName">Last Name</Label>
          <Input id="lastName" type="text" required placeholder="Gannouni" value={formData.lastName} onChange={handleChange} />
        </div>
      </div>

      {/* username */}
      <div className="flex flex-col">
        <Label htmlFor="username">Username</Label>
        <Input id="username" type="text" required placeholder="aziz123" value={formData.username} onChange={handleChange} />
      </div>

      {/* Email */}
      <div className="flex flex-col">
        <Label htmlFor="email">Email</Label>
        <Input id="email" type="email" required placeholder="aziz@example.com" value={formData.email} onChange={handleChange} />
      </div>

      {/* Password */}
      <div className="flex flex-col">
        <Label htmlFor="password">Password</Label>
        <Input id="password" type="password" required placeholder="••••••••" minLength={8} value={formData.password} onChange={handleChange} />
      </div>

      {/* Phone */}
      <div className="flex flex-col">
        <Label htmlFor="phone">Phone Number</Label>
        <Input id="phone" type="tel" pattern="^\+?[0-9\s\-\(\)]{7,20}$" placeholder="+216 99 999 999" value={formData.phone} onChange={handleChange} />
      </div>

      {/* Gender */}
      <div className="flex flex-col">
        <Label htmlFor="gender">Gender</Label>
        <Select onValueChange={handleSelectChange} value={formData.gender}>
          <SelectTrigger id="gender" className="w-full">
            <SelectValue placeholder="Select your gender" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="male">Male</SelectItem>
            <SelectItem value="female">Female</SelectItem>
            <SelectItem value="other">Other</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Image */}
      <div className="flex flex-col">
        <Label htmlFor="image">Profile Image</Label>
        <Input id="image" type="file" accept="image/*" onChange={handleImageChange} />
      </div>
      
      {/* Error global */}
      {errors.general && <p className="text-red-500 text-center">{errors.general[0]}</p>}


      {/* Success */}
      {success && <p className="text-green-600 text-center font-semibold">{success}</p>}


      {/* Submit */}
      <div className="pt-4">
        <Button type="submit" className="w-full">Sign Up</Button>
      </div>
    </form>
  )
}