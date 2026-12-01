export default function Field({ label, name, type = 'text', placeholder, autoComplete, value, onChange, inputMode }) {
  return (
    <div className="field">
      <label htmlFor={name}>{label}</label>
      <input id={name} name={name} type={type} placeholder={placeholder} autoComplete={autoComplete} value={value} onChange={onChange} inputMode={inputMode} />
    </div>
  )
}

