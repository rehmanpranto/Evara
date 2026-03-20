'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { Calendar, Upload, MapPin, DollarSign, Users, Tag } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { api, endpoints } from '@/lib/client'
import { useAuthStore } from '@/lib/store'
import { toast } from 'sonner'

const eventTypes = [
  { value: 'Music', label: '🎵 Music', color: 'bg-purple-100' },
  { value: 'Tech', label: '💻 Tech', color: 'bg-blue-100' },
  { value: 'Business', label: '💼 Business', color: 'bg-slate-100' },
  { value: 'Sports', label: '⚽ Sports', color: 'bg-green-100' },
  { value: 'Education', label: '📚 Education', color: 'bg-yellow-100' },
  { value: 'Art', label: '🎨 Art', color: 'bg-pink-100' },
  { value: 'Food', label: '🍔 Food', color: 'bg-orange-100' },
  { value: 'Networking', label: '🤝 Networking', color: 'bg-indigo-100' },
  { value: 'Other', label: '📌 Other', color: 'bg-gray-100' },
]

export default function CreateEventPage() {
  const router = useRouter()
  const { user, isAuthenticated } = useAuthStore()
  const [isLoading, setIsLoading] = useState(false)
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    event_type: 'Music',
    date_time: '',
    end_datetime: '',
    location: '',
    location_lat: '',
    location_lng: '',
    is_online: false,
    online_url: '',
    price: 0,
    currency: 'BDT',
    capacity: 100,
    tags: '',
  })
  const [imageFile, setImageFile] = useState<File | null>(null)
  const [imagePreview, setImagePreview] = useState<string>('')

  // Check if user is organizer
  if (isAuthenticated && user?.role !== 'organizer' && user?.role !== 'admin') {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Card className="max-w-md">
          <CardHeader>
            <CardTitle>Organizer Access Required</CardTitle>
            <CardDescription>
              You need an organizer account to create events
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button onClick={() => router.push('/profile')}>
              Upgrade to Organizer
            </Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setImageFile(file)
      const reader = new FileReader()
      reader.onloadend = () => {
        setImagePreview(reader.result as string)
      }
      reader.readAsDataURL(file)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!isAuthenticated) {
      toast.error('Please login to create an event')
      router.push('/login')
      return
    }

    setIsLoading(true)

    try {
      // Create form data for file upload
      const form = new FormData()
      form.append('title', formData.title)
      form.append('description', formData.description)
      form.append('event_type', formData.event_type)
      form.append('date_time', new Date(formData.date_time).toISOString())
      if (formData.end_datetime) {
        form.append('end_datetime', new Date(formData.end_datetime).toISOString())
      }
      form.append('location', formData.location)
      form.append('price', formData.price.toString())
      form.append('capacity', formData.capacity.toString())
      if (formData.tags) {
        form.append('tags', JSON.stringify(formData.tags.split(',').map(t => t.trim())))
      }
      if (imageFile) {
        form.append('file', imageFile)
      }

      const response = await api.post(endpoints.events, form, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      toast.success('Event created successfully!')
      router.push(`/events/${response.data.id}`)
    } catch (error: any) {
      console.error('Create event error:', error)
      toast.error(error.response?.data?.detail || 'Failed to create event')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-12">
      <div className="container mx-auto px-4 max-w-4xl">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2">Create New Event</h1>
          <p className="text-muted-foreground">
            Fill in the details below to create your event
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Basic Information */}
          <Card>
            <CardHeader>
              <CardTitle>Basic Information</CardTitle>
              <CardDescription>Event name, type, and description</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Title */}
              <div>
                <label className="text-sm font-medium mb-2 block">Event Title</label>
                <Input
                  placeholder="My Amazing Event"
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                  required
                  minLength={3}
                  maxLength={200}
                />
              </div>

              {/* Event Type */}
              <div>
                <label className="text-sm font-medium mb-2 block">Event Type</label>
                <div className="grid grid-cols-3 md:grid-cols-5 gap-2">
                  {eventTypes.map((type) => (
                    <button
                      key={type.value}
                      type="button"
                      onClick={() => setFormData({ ...formData, event_type: type.value })}
                      className={`p-3 rounded-lg border text-center text-sm transition-colors ${
                        formData.event_type === type.value
                          ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20'
                          : 'border-gray-300 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-800'
                      }`}
                    >
                      {type.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Description */}
              <div>
                <label className="text-sm font-medium mb-2 block">Description</label>
                <Textarea
                  placeholder="Describe your event in detail..."
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  required
                  minLength={10}
                  maxLength={5000}
                  rows={6}
                />
                <p className="text-xs text-muted-foreground mt-1">
                  {formData.description.length}/5000 characters
                </p>
              </div>
            </CardContent>
          </Card>

          {/* Date & Time */}
          <Card>
            <CardHeader>
              <CardTitle>Date & Time</CardTitle>
              <CardDescription>When is your event happening?</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium mb-2 block">Start Date & Time</label>
                  <div className="relative">
                    <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                    <Input
                      type="datetime-local"
                      value={formData.date_time}
                      onChange={(e) => setFormData({ ...formData, date_time: e.target.value })}
                      className="pl-10"
                      required
                    />
                  </div>
                </div>
                <div>
                  <label className="text-sm font-medium mb-2 block">End Date & Time (Optional)</label>
                  <div className="relative">
                    <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                    <Input
                      type="datetime-local"
                      value={formData.end_datetime}
                      onChange={(e) => setFormData({ ...formData, end_datetime: e.target.value })}
                      className="pl-10"
                    />
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Location */}
          <Card>
            <CardHeader>
              <CardTitle>Location</CardTitle>
              <CardDescription>Where is your event taking place?</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Online Toggle */}
              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  id="is_online"
                  checked={formData.is_online}
                  onChange={(e) => setFormData({ ...formData, is_online: e.target.checked })}
                  className="rounded"
                />
                <label htmlFor="is_online" className="text-sm font-medium">
                  This is an online event
                </label>
              </div>

              {formData.is_online ? (
                <div>
                  <label className="text-sm font-medium mb-2 block">Online Meeting URL</label>
                  <Input
                    type="url"
                    placeholder="https://zoom.us/j/..."
                    value={formData.online_url}
                    onChange={(e) => setFormData({ ...formData, online_url: e.target.value })}
                  />
                </div>
              ) : (
                <>
                  <div>
                    <label className="text-sm font-medium mb-2 block">Venue Name & Address</label>
                    <div className="relative">
                      <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                      <Input
                        placeholder="Hotel Ballroom, Dhaka"
                        value={formData.location}
                        onChange={(e) => setFormData({ ...formData, location: e.target.value })}
                        className="pl-10"
                        required={!formData.is_online}
                      />
                    </div>
                  </div>
                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <label className="text-sm font-medium mb-2 block">Latitude (Optional)</label>
                      <Input
                        type="number"
                        step="0.000001"
                        placeholder="23.8103"
                        value={formData.location_lat}
                        onChange={(e) => setFormData({ ...formData, location_lat: e.target.value })}
                      />
                    </div>
                    <div>
                      <label className="text-sm font-medium mb-2 block">Longitude (Optional)</label>
                      <Input
                        type="number"
                        step="0.000001"
                        placeholder="90.4125"
                        value={formData.location_lng}
                        onChange={(e) => setFormData({ ...formData, location_lng: e.target.value })}
                      />
                    </div>
                  </div>
                </>
              )}
            </CardContent>
          </Card>

          {/* Tickets & Pricing */}
          <Card>
            <CardHeader>
              <CardTitle>Tickets & Pricing</CardTitle>
              <CardDescription>Set your ticket prices and capacity</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid md:grid-cols-3 gap-4">
                <div>
                  <label className="text-sm font-medium mb-2 block">Ticket Price (৳)</label>
                  <div className="relative">
                    <DollarSign className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                    <Input
                      type="number"
                      min="0"
                      step="0.01"
                      placeholder="0"
                      value={formData.price}
                      onChange={(e) => setFormData({ ...formData, price: parseFloat(e.target.value) || 0 })}
                      className="pl-10"
                    />
                  </div>
                  <p className="text-xs text-muted-foreground mt-1">Set to 0 for free events</p>
                </div>
                <div>
                  <label className="text-sm font-medium mb-2 block">Currency</label>
                  <select
                    value={formData.currency}
                    onChange={(e) => setFormData({ ...formData, currency: e.target.value })}
                    className="input"
                  >
                    <option value="BDT">BDT (৳)</option>
                    <option value="USD">USD ($)</option>
                  </select>
                </div>
                <div>
                  <label className="text-sm font-medium mb-2 block">Capacity</label>
                  <div className="relative">
                    <Users className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                    <Input
                      type="number"
                      min="1"
                      max="10000"
                      placeholder="100"
                      value={formData.capacity}
                      onChange={(e) => setFormData({ ...formData, capacity: parseInt(e.target.value) || 100 })}
                      className="pl-10"
                    />
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Event Image */}
          <Card>
            <CardHeader>
              <CardTitle>Event Image</CardTitle>
              <CardDescription>Upload a cover image for your event</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex items-center space-x-4">
                {imagePreview ? (
                  <div className="relative w-48 h-32 rounded-lg overflow-hidden">
                    <img src={imagePreview} alt="Preview" className="w-full h-full object-cover" />
                  </div>
                ) : (
                  <div className="w-48 h-32 border-2 border-dashed border-gray-300 dark:border-gray-700 rounded-lg flex items-center justify-center">
                    <Upload className="w-8 h-8 text-muted-foreground" />
                  </div>
                )}
                <div>
                  <Input
                    type="file"
                    accept="image/*"
                    onChange={handleImageChange}
                    className="max-w-xs"
                  />
                  <p className="text-xs text-muted-foreground mt-1">
                    Recommended: 1200x800px. Max size: 5MB
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Tags */}
          <Card>
            <CardHeader>
              <CardTitle>Tags</CardTitle>
              <CardDescription>Help people find your event</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="relative">
                <Tag className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <Input
                  placeholder="concert, live music, dhaka (comma separated)"
                  value={formData.tags}
                  onChange={(e) => setFormData({ ...formData, tags: e.target.value })}
                  className="pl-10"
                />
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                Separate tags with commas
              </p>
            </CardContent>
          </Card>

          {/* Submit */}
          <div className="flex items-center justify-end space-x-4">
            <Button type="button" variant="outline" onClick={() => router.back()}>
              Cancel
            </Button>
            <Button type="submit" disabled={isLoading}>
              {isLoading ? 'Creating...' : 'Create Event'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}
