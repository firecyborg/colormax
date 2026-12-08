import { useState } from 'react'
import Field from '../../shared/components/Field.jsx'
import { resetPassword } from '../../../api/account.js'

export default function ResetPasswordForm({ onDone, onCancel }) {
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  return (
    <form noValidate onSubmit={async (event) => {
      event.preventDefault()
      const data = new FormData(event.currentTarget)
      const values = {
        username: data.get('reset-username') ?? '',
        birthday: data.get('reset-birthday') ?? '',
        newPassword: data.get('reset-password') ?? '',
        confirmPassword: data.get('reset-confirm') ?? '',
      }
      if (values.newPassword !== values.confirmPassword) {
        setError('Paroolid ei kattu.')
        return
      }

      setError('')
      setIsSubmitting(true)
      try {
        const result = await resetPassword(values)
        onDone(result.message)
      } catch (err) {
        setError(err.message)
      } finally {
        setIsSubmitting(false)
      }
    }}>
      <Field label="Email / Kasutajanimi" name="reset-username" placeholder="nimi@epost.ee või kasutajanimi" autoComplete="username" />
      <Field label="Sünnipäev" name="reset-birthday" placeholder="dd/mm/yyyy" autoComplete="bday" />
      <Field label="Uus parool" name="reset-password" type="password" placeholder="••••••••" autoComplete="new-password" />
      <Field label="Korda uut parooli" name="reset-confirm" type="password" placeholder="••••••••" autoComplete="new-password" />
      {error && <ul role="alert"><li>{error}</li></ul>}
      <button className="primary-button" type="submit" disabled={isSubmitting}>
        {isSubmitting ? 'Salvestan…' : 'Muuda parool'}
      </button>
      <button className="text-button" type="button" onClick={onCancel}>Tagasi sisselogimisele</button>
    </form>
  )
}