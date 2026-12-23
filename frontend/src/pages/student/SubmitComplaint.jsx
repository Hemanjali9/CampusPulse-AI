import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { ImagePlus, UploadCloud } from 'lucide-react'
import toast from 'react-hot-toast'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../../contexts/AuthContext'
import { complaintService } from '../../services/complaintService'
import { apiErrorMessage } from '../../services/api'

const schema = z.object({
  title: z.string().min(5, 'Title must have at least 5 characters'),
  description: z.string().min(10, 'Description must have at least 10 characters'),
  category: z.string().min(1, 'Select a category'),
  subcategory: z.string().optional(),
  campus_building: z.string().optional(),
  floor: z.string().optional(),
  room_number: z.string().optional(),
})

export default function SubmitComplaint() {
  const { isMock } = useAuth()
  const navigate = useNavigate()
  const [files, setFiles] = useState([])
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm({ resolver: zodResolver(schema) })

  const onSubmit = async (values) => {
    if (files.some((file) => file.size > 5 * 1024 * 1024)) {
      toast.error('Each attachment must be 5 MB or smaller.')
      return
    }
    try {
      if (isMock) {
        toast.success('Demo complaint created')
        navigate('/student/my-complaints')
        return
      }
      const response = await complaintService.create({
        ...values,
        image_references: [],
      })
      const complaint = response.data.data?.complaint
      if (complaint && files.length) {
        await Promise.all(files.map((file) => {
          const formData = new FormData()
          formData.append('file', file)
          return complaintService.attachments(complaint.id, formData)
        }))
      }
      toast.success('Complaint submitted successfully')
      navigate(complaint ? `/student/complaints/${complaint.id}` : '/student/my-complaints')
    } catch (error) {
      toast.error(apiErrorMessage(error))
    }
  }

  const addFiles = (event) => {
    const allowed = ['image/jpeg', 'image/png', 'application/pdf']
    const selected = Array.from(event.target.files).filter((file) => allowed.includes(file.type))
    setFiles((current) => [...current, ...selected].slice(0, 5))
  }

  return (
    <div className="page narrow-page">
      <div className="page-heading"><div><span>New report</span><h1>Submit a complaint</h1><p>Provide enough detail for the correct team to respond.</p></div></div>
      <form className="panel form-panel" onSubmit={handleSubmit(onSubmit)}>
        <section><h2>Issue details</h2>
          <label>Complaint title<input {...register('title')} placeholder="Short, specific title" />{errors.title && <span className="field-error">{errors.title.message}</span>}</label>
          <label>Detailed description<textarea {...register('description')} rows="5" placeholder="Describe what happened, when it started and what impact it has." />{errors.description && <span className="field-error">{errors.description.message}</span>}</label>
          <div className="form-grid">
            <label>Category<select {...register('category')} defaultValue=""><option value="">Select category</option>{['CLASSROOM','LABORATORY','WIFI_NETWORK','HOSTEL','TRANSPORT','LIBRARY','ELECTRICITY','WATER_SUPPLY','CLEANLINESS','SECURITY','ADMINISTRATION','OTHER'].map((category) => <option key={category} value={category}>{category.replaceAll('_',' ')}</option>)}</select>{errors.category && <span className="field-error">{errors.category.message}</span>}</label>
            <label>Subcategory (optional)<input {...register('subcategory')} placeholder="Example: ceiling projector" /></label>
          </div>
        </section>
        <section><h2>Location</h2><div className="form-grid">
          <label>Building<input {...register('campus_building')} placeholder="Academic Block A" /></label>
          <label>Floor<input {...register('floor')} placeholder="3" /></label>
          <label>Room number<input {...register('room_number')} placeholder="301" /></label>
        </div></section>
        <section><h2>Attachments</h2>
          <label className="upload-box"><UploadCloud /><strong>Choose images or PDF files</strong><span>JPEG, PNG or PDF · 5 MB each</span><input type="file" multiple accept=".jpg,.jpeg,.png,.pdf" onChange={addFiles} /></label>
          {files.length > 0 && <div className="file-list">{files.map((file) => <div key={file.name}><ImagePlus size={16}/><span>{file.name}</span><button type="button" onClick={() => setFiles(files.filter((item) => item !== file))}>Remove</button></div>)}</div>}
        </section>
        <div className="form-actions"><button type="button" className="button button-secondary" onClick={() => navigate(-1)}>Cancel</button><button className="button button-primary" disabled={isSubmitting}>{isSubmitting ? 'Submitting...' : 'Submit complaint'}</button></div>
      </form>
    </div>
  )
}
