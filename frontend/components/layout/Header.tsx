import Link from 'next/link'
import { Calendar, MapPin, Search, Menu, User, Ticket, Bell } from 'lucide-react'
import { Button } from '@/components/ui/button'

interface HeaderProps {
  user?: any
}

export function Header({ user }: HeaderProps) {
  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container mx-auto px-4 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-center space-x-2">
          <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-primary-700 rounded-lg flex items-center justify-center">
            <Calendar className="w-6 h-6 text-white" />
          </div>
          <span className="text-xl font-bold font-heading">Evara</span>
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden md:flex items-center space-x-6">
          <Link href="/events" className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors">
            Browse Events
          </Link>
          <Link href="/events?category=Music" className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors">
            Music
          </Link>
          <Link href="/events?category=Tech" className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors">
            Tech
          </Link>
          <Link href="/events?category=Business" className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors">
            Business
          </Link>
        </nav>

        {/* Search Bar */}
        <div className="hidden lg:flex items-center flex-1 max-w-md mx-8">
          <div className="relative w-full">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <input
              type="search"
              placeholder="Search events..."
              className="input pl-10"
            />
          </div>
        </div>

        {/* Actions */}
        <div className="flex items-center space-x-4">
          {user ? (
            <>
              {user.role === 'organizer' && (
                <Link href="/organizer/dashboard">
                  <Button variant="outline" size="sm">
                    Organizer Dashboard
                  </Button>
                </Link>
              )}
              <Link href="/tickets">
                <Button variant="ghost" size="icon" className="relative">
                  <Ticket className="w-5 h-5" />
                </Button>
              </Link>
              <Link href="/notifications">
                <Button variant="ghost" size="icon" className="relative">
                  <Bell className="w-5 h-5" />
                  <span className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
                    3
                  </span>
                </Button>
              </Link>
              <Link href="/profile">
                <Button variant="ghost" size="icon">
                  <User className="w-5 h-5" />
                </Button>
              </Link>
            </>
          ) : (
            <>
              <Link href="/login">
                <Button variant="ghost" size="sm">
                  Login
                </Button>
              </Link>
              <Link href="/signup">
                <Button size="sm">
                  Sign Up
                </Button>
              </Link>
            </>
          )}
          
          {/* Mobile Menu */}
          <Button variant="ghost" size="icon" className="md:hidden">
            <Menu className="w-5 h-5" />
          </Button>
        </div>
      </div>
    </header>
  )
}
