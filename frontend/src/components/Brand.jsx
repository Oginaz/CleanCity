import { Leaf } from 'lucide-react'
import { Link } from 'react-router-dom'
export default function Brand({ light = false }) { return <Link className={`brand ${light ? 'brand-light' : ''}`} to="/"><span className="brand-mark"><Leaf size={19} strokeWidth={2.4} /></span><span>Clean<span>City</span></span></Link> }
