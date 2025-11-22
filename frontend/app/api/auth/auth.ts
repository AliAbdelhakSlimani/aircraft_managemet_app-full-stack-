export interface RegisterFormData {
  firstName: string
  lastName: string
  email: string
  password: string
  phone: string
  gender: string
  image: File | null
  username: string
}

export async function registerUser(formData: RegisterFormData) {
  const formDataToSend = new FormData()
  formDataToSend.append("username", formData.username)
  formDataToSend.append("first_name", formData.firstName)
  formDataToSend.append("last_name", formData.lastName)
  formDataToSend.append("email", formData.email)
  formDataToSend.append("password", formData.password)
  formDataToSend.append("phone_number", formData.phone)
  formDataToSend.append("sexe", formData.gender)
  if (formData.image) {
    formDataToSend.append("image", formData.image)
  }

  const response = await fetch("http://localhost:8000/api/ajouter_user/", {
    method: "POST",
    body: formDataToSend,
  })
  const data = await response.json()
  if (!response.ok) {
    const message = typeof data === "object" ? JSON.stringify(data) : "Signup failed" // #If the error is an OBJECT  convert it to text.Otherwise  show Signup failed 
    throw new Error(message)
  }

  return data
}


export interface LoginFormData {
  email: string
  password: string
}

export async function loginUser(formData: LoginFormData) {
  const response = await fetch("http://127.0.0.1:8000/api/token/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      email: formData.email,
      password: formData.password,
    }),
  })

  if (!response.ok) {
    const errorData = await response.json()
    throw new Error(errorData.detail || "Login failed")
  }

  return await response.json()
}

