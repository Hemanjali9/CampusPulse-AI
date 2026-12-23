import { useEffect, useState } from 'react'
import { MapPin } from 'lucide-react'
import { useAuth } from '../../contexts/AuthContext'
import { adminService } from '../../services/adminService'

export default function Heatmap() {
  const { isMock } = useAuth()
  const [locations, setLocations] = useState([
    { campus_building: 'Academic Block A', count: 38, severity: { HIGH: 8, CRITICAL: 2 } },
    { campus_building: 'Central Library', count: 24, severity: { HIGH: 5, CRITICAL: 1 } },
    { campus_building: 'Hostel Block C', count: 31, severity: { HIGH: 9, CRITICAL: 3 } },
  ])

  useEffect(() => {
    if (isMock) return
    adminService.heatmap().then((response) => setLocations(response.data.data?.locations || [])).catch(() => setLocations([]))
  }, [isMock])

  return <div className="page"><div className="page-heading"><div><span>Campus locations</span><h1>Issue heatmap</h1><p>Location-based complaint concentrations from backend data.</p></div></div><section className="panel heatmap-panel"><div className="heatmap-list">{locations.map((location) => <article key={location.campus_building}><div className="map-marker"><MapPin/></div><div><h2>{location.campus_building}</h2><p>{location.count} complaints</p></div><span className="badge badge-red">{location.severity?.CRITICAL || 0} critical</span></article>)}</div><div className="map-notice"><strong>Coordinates unavailable</strong><p>The backend reports location names only. A geographic map is not shown so no campus coordinates are invented.</p></div></section></div>
}
