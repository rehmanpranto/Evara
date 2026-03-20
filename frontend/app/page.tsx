'use client'

import { useState, useEffect } from 'react'
import { Header } from '@/components/layout/Header'
import { Footer } from '@/components/layout/Footer'
import { EventCard } from '@/components/events/EventCard'
import { EventFilters } from '@/components/events/EventFilters'
import { Button } from '@/components/ui/button'
import { api, endpoints } from '@/lib/client'
import { Event } from '@/lib/types'
import { useAuthStore } from '@/lib/store'
import { Calendar, MapPin, Music, Sparkles, TrendingUp } from 'lucide-react'
import Link from 'next/link'
import { toast } from 'sonner'

export default function HomePage() {
  const { user } = useAuthStore()
  const [trendingEvents, setTrendingEvents] = useState<Event[]>([])
  const [recentEvents, setRecentEvents] = useState<Event[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [filters, setFilters] = useState({})

  useEffect(() => {
    loadEvents()
  }, [])

  const loadEvents = async () => {
    try {
      setIsLoading(true)
      
      // Load trending events
      const trendingRes = await api.get(endpoints.trendingEvents)
      setTrendingEvents(trendingRes.data || [])
      
      // Load recent events
      const recentRes = await api.get(endpoints.events, { params: { limit: 8 } })
      setRecentEvents(recentRes.data?.data || [])
    } catch (error) {
      console.error('Error loading events:', error)
      toast.error('Failed to load events')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex flex-col">
      <Header user={user} />

      <main className="flex-1">
        {/* Hero Section */}
        <section className="relative py-20 bg-gradient-to-br from-primary-50 via-white to-secondary-50 dark:from-gray-900 dark:via-gray-900 dark:to-gray-800 overflow-hidden">
          <div className="absolute inset-0 bg-grid-pattern opacity-5"></div>
          <div className="container mx-auto px-4 relative">
            <div className="max-w-3xl mx-auto text-center">
              <h1 className="text-4xl md:text-6xl font-bold font-heading mb-6 bg-gradient-to-r from-primary-600 to-secondary-600 bg-clip-text text-transparent">
                Discover Amazing Events in Bangladesh
              </h1>
              <p className="text-lg md:text-xl text-muted-foreground mb-8">
                Find and attend music concerts, tech conferences, sports events, and more. 
                Create your own events and connect with your community.
              </p>
              
              {/* Search Bar */}
              <div className="flex flex-col md:flex-row gap-4 max-w-2xl mx-auto">
                <div className="flex-1 relative">
                  <input
                    type="search"
                    placeholder="Search events, artists, venues..."
                    className="input h-12 text-base shadow-lg"
                  />
                </div>
                <Button size="lg" className="h-12 px-8 shadow-lg">
                  Search
                </Button>
              </div>

              {/* Quick Stats */}
              <div className="grid grid-cols-3 gap-8 mt-12 max-w-xl mx-auto">
                <div>
                  <div className="text-3xl font-bold text-primary-600">500+</div>
                  <div className="text-sm text-muted-foreground">Events Monthly</div>
                </div>
                <div>
                  <div className="text-3xl font-bold text-primary-600">50K+</div>
                  <div className="text-sm text-muted-foreground">Happy Attendees</div>
                </div>
                <div>
                  <div className="text-3xl font-bold text-primary-600">200+</div>
                  <div className="text-sm text-muted-foreground">Organizers</div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Categories Section */}
        <section className="py-12 bg-white dark:bg-gray-900">
          <div className="container mx-auto px-4">
            <h2 className="text-2xl font-bold mb-8 text-center">Browse by Category</h2>
            <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-8 gap-4">
              {[
                { icon: Music, label: 'Music', color: 'bg-purple-100 text-purple-600 dark:bg-purple-900 dark:text-purple-400' },
                { icon: Sparkles, label: 'Tech', color: 'bg-blue-100 text-blue-600 dark:bg-blue-900 dark:text-blue-400' },
                { icon: TrendingUp, label: 'Business', color: 'bg-slate-100 text-slate-600 dark:bg-slate-900 dark:text-slate-400' },
                { icon: MapPin, label: 'Sports', color: 'bg-green-100 text-green-600 dark:bg-green-900 dark:text-green-400' },
                { icon: Calendar, label: 'Education', color: 'bg-yellow-100 text-yellow-600 dark:bg-yellow-900 dark:text-yellow-400' },
                { icon: Sparkles, label: 'Art', color: 'bg-pink-100 text-pink-600 dark:bg-pink-900 dark:text-pink-400' },
                { icon: Sparkles, label: 'Food', color: 'bg-orange-100 text-orange-600 dark:bg-orange-900 dark:text-orange-400' },
                { icon: Sparkles, label: 'Networking', color: 'bg-indigo-100 text-indigo-600 dark:bg-indigo-900 dark:text-indigo-400' },
              ].map((category) => (
                <Link
                  key={category.label}
                  href={`/events?category=${category.label}`}
                  className="flex flex-col items-center p-4 rounded-xl hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
                >
                  <div className={`w-14 h-14 rounded-full ${category.color} flex items-center justify-center mb-2`}>
                    <category.icon className="w-7 h-7" />
                  </div>
                  <span className="text-sm font-medium">{category.label}</span>
                </Link>
              ))}
            </div>
          </div>
        </section>

        {/* Trending Events Section */}
        <section className="py-12 bg-gray-50 dark:bg-gray-900">
          <div className="container mx-auto px-4">
            <div className="flex items-center justify-between mb-8">
              <div>
                <h2 className="text-2xl font-bold">🔥 Trending Events</h2>
                <p className="text-muted-foreground">Don't miss out on these popular events</p>
              </div>
              <Link href="/events">
                <Button variant="outline">View All</Button>
              </Link>
            </div>

            {isLoading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {[...Array(4)].map((_, i) => (
                  <div key={i} className="card h-full animate-pulse">
                    <div className="h-48 bg-gray-200 dark:bg-gray-800"></div>
                    <div className="p-4 space-y-3">
                      <div className="h-4 bg-gray-200 dark:bg-gray-800 rounded w-3/4"></div>
                      <div className="h-4 bg-gray-200 dark:bg-gray-800 rounded w-1/2"></div>
                      <div className="h-4 bg-gray-200 dark:bg-gray-800 rounded w-full"></div>
                    </div>
                  </div>
                ))}
              </div>
            ) : trendingEvents.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {trendingEvents.slice(0, 4).map((event) => (
                  <EventCard key={event.id} event={event} />
                ))}
              </div>
            ) : (
              <div className="text-center py-12 text-muted-foreground">
                No trending events at the moment
              </div>
            )}
          </div>
        </section>

        {/* Recent Events Section */}
        <section className="py-12 bg-white dark:bg-gray-900">
          <div className="container mx-auto px-4">
            <div className="flex items-center justify-between mb-8">
              <div>
                <h2 className="text-2xl font-bold">📅 Recent Events</h2>
                <p className="text-muted-foreground">Latest events added to the platform</p>
              </div>
              <Link href="/events">
                <Button variant="outline">View All</Button>
              </Link>
            </div>

            {isLoading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {[...Array(4)].map((_, i) => (
                  <div key={i} className="card h-full animate-pulse">
                    <div className="h-48 bg-gray-200 dark:bg-gray-800"></div>
                    <div className="p-4 space-y-3">
                      <div className="h-4 bg-gray-200 dark:bg-gray-800 rounded w-3/4"></div>
                      <div className="h-4 bg-gray-200 dark:bg-gray-800 rounded w-1/2"></div>
                      <div className="h-4 bg-gray-200 dark:bg-gray-800 rounded w-full"></div>
                    </div>
                  </div>
                ))}
              </div>
            ) : recentEvents.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {recentEvents.map((event) => (
                  <EventCard key={event.id} event={event} />
                ))}
              </div>
            ) : (
              <div className="text-center py-12 text-muted-foreground">
                No recent events at the moment
              </div>
            )}
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-16 bg-gradient-to-r from-primary-600 to-primary-700 text-white">
          <div className="container mx-auto px-4 text-center">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Ready to Create Your Event?
            </h2>
            <p className="text-lg mb-8 opacity-90 max-w-2xl mx-auto">
              Join hundreds of organizers using Evara to manage and sell tickets for their events.
              Get started for free today.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/create-event">
                <Button size="lg" variant="secondary" className="h-12 px-8">
                  Create Event
                </Button>
              </Link>
              <Link href="/pricing">
                <Button size="lg" variant="outline" className="h-12 px-8 bg-white/10 text-white border-white/20 hover:bg-white/20">
                  View Pricing
                </Button>
              </Link>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  )
}
