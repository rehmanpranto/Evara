import { Button } from '@/components/ui/button'
import { Calendar, Clock, MapPin, Filter } from 'lucide-react'

interface EventFiltersProps {
  filters: {
    category?: string
    dateRange?: string
    priceRange?: string
    location?: string
  }
  onFilterChange: (filters: any) => void
}

export function EventFilters({ filters, onFilterChange }: EventFiltersProps) {
  const categories = [
    { value: 'all', label: 'All Categories' },
    { value: 'Music', label: '🎵 Music' },
    { value: 'Tech', label: '💻 Tech' },
    { value: 'Business', label: '💼 Business' },
    { value: 'Sports', label: '⚽ Sports' },
    { value: 'Education', label: '📚 Education' },
    { value: 'Art', label: '🎨 Art' },
    { value: 'Food', label: '🍔 Food' },
    { value: 'Networking', label: '🤝 Networking' },
  ]

  const dateRanges = [
    { value: 'all', label: 'Any Time' },
    { value: 'today', label: 'Today' },
    { value: 'week', label: 'This Week' },
    { value: 'month', label: 'This Month' },
    { value: 'future', label: 'Future' },
  ]

  const priceRanges = [
    { value: 'all', label: 'Any Price' },
    { value: 'free', label: 'Free' },
    { value: 'paid', label: 'Paid' },
    { value: 'under1000', label: 'Under ৳1000' },
    { value: 'under5000', label: 'Under ৳5000' },
  ]

  return (
    <div className="space-y-4">
      {/* Mobile Filter Toggle */}
      <div className="lg:hidden">
        <Button variant="outline" className="w-full" onClick={() => {}}>
          <Filter className="w-4 h-4 mr-2" />
          Filters
        </Button>
      </div>

      {/* Desktop Filters */}
      <div className="hidden lg:grid grid-cols-4 gap-4">
        {/* Category */}
        <div>
          <label className="text-sm font-medium mb-2 block">Category</label>
          <select
            value={filters.category || 'all'}
            onChange={(e) => onFilterChange({ ...filters, category: e.target.value })}
            className="input"
          >
            {categories.map((cat) => (
              <option key={cat.value} value={cat.value}>
                {cat.label}
              </option>
            ))}
          </select>
        </div>

        {/* Date Range */}
        <div>
          <label className="text-sm font-medium mb-2 block">Date</label>
          <select
            value={filters.dateRange || 'all'}
            onChange={(e) => onFilterChange({ ...filters, dateRange: e.target.value })}
            className="input"
          >
            {dateRanges.map((range) => (
              <option key={range.value} value={range.value}>
                {range.label}
              </option>
            ))}
          </select>
        </div>

        {/* Price Range */}
        <div>
          <label className="text-sm font-medium mb-2 block">Price</label>
          <select
            value={filters.priceRange || 'all'}
            onChange={(e) => onFilterChange({ ...filters, priceRange: e.target.value })}
            className="input"
          >
            {priceRanges.map((range) => (
              <option key={range.value} value={range.value}>
                {range.label}
              </option>
            ))}
          </select>
        </div>

        {/* Location */}
        <div>
          <label className="text-sm font-medium mb-2 block">Location</label>
          <div className="relative">
            <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <input
              type="text"
              placeholder="Dhaka, Chittagong..."
              value={filters.location || ''}
              onChange={(e) => onFilterChange({ ...filters, location: e.target.value })}
              className="input pl-10"
            />
          </div>
        </div>
      </div>

      {/* Quick Filters */}
      <div className="flex flex-wrap gap-2">
        <Button
          variant="outline"
          size="sm"
          onClick={() => onFilterChange({ ...filters, dateRange: 'today' })}
          className={filters.dateRange === 'today' ? 'bg-primary-100 dark:bg-primary-900' : ''}
        >
          <Clock className="w-4 h-4 mr-1" />
          Today
        </Button>
        <Button
          variant="outline"
          size="sm"
          onClick={() => onFilterChange({ ...filters, dateRange: 'week' })}
          className={filters.dateRange === 'week' ? 'bg-primary-100 dark:bg-primary-900' : ''}
        >
          <Calendar className="w-4 h-4 mr-1" />
          This Week
        </Button>
        <Button
          variant="outline"
          size="sm"
          onClick={() => onFilterChange({ ...filters, priceRange: 'free' })}
          className={filters.priceRange === 'free' ? 'bg-primary-100 dark:bg-primary-900' : ''}
        >
          Free Events
        </Button>
      </div>
    </div>
  )
}
