import { Event } from '@/lib/types'
import { formatCurrency, formatDate, getEventTypeColor, truncateText } from '@/lib/utils'
import { Calendar, MapPin, Users } from 'lucide-react'
import Image from 'next/image'
import Link from 'next/link'

interface EventCardProps {
  event: Event
}

export function EventCard({ event }: EventCardProps) {
  const isFree = event.price === 0
  const ticketsAvailable = event.capacity - event.tickets_sold
  
  return (
    <Link href={`/events/${event.id}`}>
      <div className="card card-hover overflow-hidden group h-full flex flex-col">
        {/* Event Image */}
        <div className="relative h-48 w-full overflow-hidden">
          {event.image_url ? (
            <Image
              src={event.image_url}
              alt={event.title}
              fill
              className="object-cover group-hover:scale-105 transition-transform duration-300"
              sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
            />
          ) : (
            <div className="w-full h-full bg-gradient-to-br from-primary-100 to-primary-200 dark:from-primary-900 dark:to-primary-800 flex items-center justify-center">
              <Calendar className="w-16 h-16 text-primary-500/50" />
            </div>
          )}
          
          {/* Promoted Badge */}
          {event.is_promoted && (
            <div className="absolute top-2 left-2">
              <span className="badge bg-yellow-500 text-white">
                ⭐ Featured
              </span>
            </div>
          )}
          
          {/* Event Type Badge */}
          <div className="absolute top-2 right-2">
            <span className={`badge ${getEventTypeColor(event.event_type)}`}>
              {event.event_type}
            </span>
          </div>
        </div>

        {/* Event Details */}
        <div className="p-4 flex-1 flex flex-col">
          {/* Date */}
          <div className="flex items-center text-sm text-muted-foreground mb-2">
            <Calendar className="w-4 h-4 mr-1" />
            {formatDate(event.date_time, { 
              month: 'short', 
              day: 'numeric', 
              year: 'numeric',
              hour: '2-digit',
              minute: '2-digit'
            })}
          </div>

          {/* Title */}
          <h3 className="font-semibold text-lg mb-2 line-clamp-2 group-hover:text-primary-600 transition-colors">
            {truncateText(event.title, 60)}
          </h3>

          {/* Description */}
          <p className="text-sm text-muted-foreground mb-4 line-clamp-2 flex-1">
            {truncateText(event.description, 100)}
          </p>

          {/* Location */}
          <div className="flex items-center text-sm text-muted-foreground mb-3">
            <MapPin className="w-4 h-4 mr-1" />
            <span className="line-clamp-1">{event.location}</span>
          </div>

          {/* Footer */}
          <div className="flex items-center justify-between pt-3 border-t">
            {/* Price */}
            <div>
              {isFree ? (
                <span className="text-lg font-bold text-green-600 dark:text-green-400">
                  Free
                </span>
              ) : (
                <span className="text-lg font-bold">
                  {formatCurrency(event.price, event.currency)}
                </span>
              )}
            </div>

            {/* Tickets Available */}
            <div className="flex items-center text-sm text-muted-foreground">
              <Users className="w-4 h-4 mr-1" />
              {ticketsAvailable} left
            </div>
          </div>
        </div>
      </div>
    </Link>
  )
}
