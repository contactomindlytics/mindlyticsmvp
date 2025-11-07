import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/auth'
// Usamos navegación directa al endpoint de auth para evitar CORS/set-cookie vía XHR

export default function Login() {
  const [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()
  const [isSignUp, setIsSignUp] = useState(false)
  const [remember, setRemember] = useState<boolean>(() => {
    const v = localStorage.getItem('mindlytics_remember_me')
    return v === 'true'
  })
  const [email, setEmail] = useState(() => localStorage.getItem('mindlytics_email') || '')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const token = useAuthStore((s) => s.token)
  

  const handleGoogleLogin = async () => {
    try {
      const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
      // Navegación top-level al backend: setea cookie 'oauth_state' y redirige a Google
      window.location.href = `${apiBase.replace(/\/$/, '')}/auth/google/start`
    } catch (e: any) {
      setError(e?.message || 'No se pudo iniciar sesión con Google')
    }
  }

  useEffect(() => {
    localStorage.setItem('mindlytics_remember_me', String(remember))
    if (!remember) {
      // Si el usuario desactiva “Guardar sesión”, limpiamos el correo almacenado
      localStorage.removeItem('mindlytics_email')
    }
  }, [remember])

  useEffect(() => {
    // Persistimos el correo cuando “Guardar sesión” está activo
    if (remember) {
      localStorage.setItem('mindlytics_email', email)
    }
  }, [email, remember])

  useEffect(() => {
    // Si ya hay token (rehidratado), evitamos que el usuario tenga que iniciar sesión de nuevo
    if (token) {
      navigate('/dashboard', { replace: true })
    }
  }, [token, navigate])

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-[#001F3F] via-[#1E488F] to-[#00804C]">
      <div className="relative w-full max-w-md rounded-2xl border border-white/15 bg-white/5 backdrop-blur-sm p-6 shadow-xl" role="form" aria-label={isSignUp ? 'Crear cuenta' : 'Inicio de sesión'}>
        <div className="absolute -top-3 -left-3 h-10 w-10 rounded-full bg-[#DBE64C]" aria-hidden="true" />
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-xl font-semibold text-[#F6F7ED]">{isSignUp ? 'Crear cuenta' : 'Iniciar sesión'}</h1>
          <button
            className="text-xs rounded-full bg-white/10 px-3 py-1 text-[#F6F7ED]/80 hover:bg-white/20 focus-visible:ring-2"
            onClick={() => setIsSignUp((v) => !v)}
            aria-label={isSignUp ? 'Cambiar a iniciar sesión' : 'Cambiar a crear cuenta'}
          >
            {isSignUp ? 'Tengo cuenta' : 'Crear cuenta'}
          </button>
        </div>
        <p className="text-sm mb-6 text-[#F6F7ED]/80">
          {isSignUp
            ? 'Crea tu espacio y empieza a trabajar más claro y productivo.'
            : 'Accede para continuar con tu trabajo de forma segura.'}
        </p>
        {error && (
          <div className="mb-4 rounded border border-red-400/50 bg-[#001F3F]/50 px-3 py-2 text-sm text-[#F6F7ED]" role="alert">
            {error}
          </div>
        )}

        <div className="space-y-3">
          <div>
            <label htmlFor="email" className="block text-xs text-[#F6F7ED]/70">Correo electrónico</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 w-full rounded-md border border-white/20 bg-white/10 px-3 py-2 text-[#F6F7ED] placeholder-white/50 focus:outline-none focus-visible:ring-2"
              placeholder="tucorreo@empresa.com"
            />
          </div>
          <div>
            <label htmlFor="password" className="block text-xs text-[#F6F7ED]/70">Contraseña</label>
            <div className="mt-1 flex items-center gap-2">
              <input
                id="password"
                type={showPassword ? 'text' : 'password'}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="flex-1 rounded-md border border-white/20 bg-white/10 px-3 py-2 text-[#F6F7ED] placeholder-white/50 focus:outline-none focus-visible:ring-2"
                placeholder="••••••••"
              />
              <button
                type="button"
                onClick={() => setShowPassword((v) => !v)}
                className="rounded-md bg-white/10 px-2 py-2 text-xs text-[#F6F7ED]/80 hover:bg-white/20 focus-visible:ring-2"
                aria-label={showPassword ? 'Ocultar contraseña' : 'Mostrar contraseña'}
              >
                {showPassword ? 'Ocultar' : 'Mostrar'}
              </button>
            </div>
          </div>
          <div className="flex items-center justify-between">
            <label className="flex items-center gap-2 text-xs text-[#F6F7ED]/80">
              <input
                type="checkbox"
                checked={remember}
                onChange={(e) => setRemember(e.target.checked)}
              />
              Guardar sesión
            </label>
            <a href="#" className="text-xs text-[#DBE64C] hover:underline">¿Olvidaste tu contraseña?</a>
          </div>
        </div>

        <button
          className="mt-4 group w-full inline-flex items-center justify-center gap-2 rounded-lg bg-[#DBE64C] px-4 py-2 font-medium text-[#001F3F] shadow hover:bg-[#cfe043] focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#DBE64C] focus-visible:ring-offset-[#001F3F]"
          onClick={handleGoogleLogin}
          aria-label={isSignUp ? 'Crear cuenta con Google' : 'Iniciar sesión con Google'}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true" className="opacity-80">
            <path d="M12 12v-1h11v2H12v-1Z" fill="currentColor"/>
            <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" opacity=".25"/>
          </svg>
          {isSignUp ? 'Crear cuenta con Google' : 'Entrar con Google'}
        </button>

        <div className="mt-6 flex items-center justify-between text-xs text-[#F6F7ED]/70">
          <span>Protegido y minimalista</span>
          <div className="flex -space-x-1" aria-hidden="true">
            <span className="h-2 w-2 rounded-full bg-[#74C365]" />
            <span className="h-2 w-2 rounded-full bg-[#00804C]" />
            <span className="h-2 w-2 rounded-full bg-[#1E488F]" />
          </div>
        </div>
      </div>
    </div>
  )
}