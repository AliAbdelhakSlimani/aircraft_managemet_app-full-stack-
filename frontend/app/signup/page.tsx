
import { Form } from './form'; 


export default function SignUpPage() {
  return (
    <div className="h-screen w-screen flex justify-center items-center bg-indigo-100">
      <div className="shadow-xl px-8 py-8 bg-white rounded-xl">
        <h1 className='font-semibold text -2xl py-8'>Create your Account</h1>
        <Form />
        <p className="text-sm text-center text-gray-600">
        Have an account?{" "}
        <a href="/signin" className="text-blue-600 hover:underline">
          Sign in
        </a>
      </p>
      </div>
    </div>
  );
}
