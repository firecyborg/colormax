import { useState } from 'react'
import Logo from '../shared/components/Logo.jsx'
import LoginForm from './components/LoginForm.jsx'
import ResetPasswordForm from './components/ResetPasswordForm.jsx'

export default function LoginPage({ onRegister, onContinue, onHome }) {
  const [resetting, setResetting] = useState(false)
  const [notice, setNotice] = useState('')

  return (
    <section className="auth-card login-card" aria-label="Sisselogimine">
      <button className="auth-home" type="button" onClick={onHome} aria-label="Avaleht"><Logo /></button>
      <header className="welcome">
        <h1>{resetting ? 'Taasta parool' : 'Tere tulemast tagasi'}</h1>
        <p>{resetting ? 'Sisesta kasutajanimi, sünnipäev ja uus parool' : 'Logi enda kontosse sisse, et jätkata'}</p>
      </header>
      {notice && <p role="status">{notice}</p>}
      {resetting
        ? <ResetPasswordForm
            onDone={(message) => { setNotice(message); setResetting(false) }}
            onCancel={() => setResetting(false)}
          />
        : <LoginForm onContinue={onContinue} onForgot={() => { setNotice(''); setResetting(true) }} />}
      <footer className="auth-footer">
        <span>Pole veel kontot?</span>
        <button className="text-button" type="button" onClick={onRegister}>Loo kasutaja</button>
      </footer>
    </section>
  )
}