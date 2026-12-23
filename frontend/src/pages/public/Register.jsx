import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { useAuth } from '../../contexts/AuthContext'
import { apiErrorMessage } from '../../services/api'

const schema = z.object({
  full_name: z.string().min(2, 'Full name is required'),
  email: z.string().email('Enter a valid college email'),
  student_id: z.string().min(3, 'Student ID is required'),
  department: z.string().min(1, 'Department is required'),
  year_of_study: z.coerce.number().min(1).max(8),
  phone: z.string().optional(),
  password: z.string().min(8, 'Use at least 8 characters'),
  confirm_password: z.string(),
}).refine((values) => values.password === values.confirm_password, {
  path: ['confirm_password'], message: 'Passwords do not match',
})

export default function Register() {
  const { register: registerUser, isMock } = useAuth()
  const navigate = useNavigate()
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm({ resolver: zodResolver(schema) })

  const onSubmit = async (values) => {
    try {
      await registerUser(values)
      toast.success('Student account created')
      navigate(isMock ? '/student/dashboard' : '/login')
    } catch (error) {
      toast.error(apiErrorMessage(error))
    }
  }

  return (
    <main className="auth-page register-page">
      <section className="auth-card register-card">
        <h1>Create student account</h1>
        <p>Submit campus issues and track them through resolution.</p>
        <form onSubmit={handleSubmit(onSubmit)}>
          <div className="form-grid">
            <label>Full name<input {...register('full_name')} placeholder="Your full name" />{errors.full_name && <span className="field-error">{errors.full_name.message}</span>}</label>
            <label>College email<input type="email" {...register('email')} placeholder="you@college.edu" />{errors.email && <span className="field-error">{errors.email.message}</span>}</label>
            <label>Student ID<input {...register('student_id')} placeholder="STU001" />{errors.student_id && <span className="field-error">{errors.student_id.message}</span>}</label>
            <label>Department<input {...register('department')} placeholder="Computer Science" />{errors.department && <span className="field-error">{errors.department.message}</span>}</label>
            <label>Academic year<select {...register('year_of_study')}><option value="1">Year 1</option><option value="2">Year 2</option><option value="3">Year 3</option><option value="4">Year 4</option></select></label>
            <label>Phone (optional)<input {...register('phone')} placeholder="+1..." /></label>
            <label>Password<input type="password" {...register('password')} />{errors.password && <span className="field-error">{errors.password.message}</span>}</label>
            <label>Confirm password<input type="password" {...register('confirm_password')} />{errors.confirm_password && <span className="field-error">{errors.confirm_password.message}</span>}</label>
          </div>
          <button className="button button-primary button-full" disabled={isSubmitting}>{isSubmitting ? 'Creating account...' : 'Create account'}</button>
        </form>
        <p className="auth-switch">Already have an account? <Link to="/login">Sign in</Link></p>
      </section>
    </main>
  )
}
