import axios from 'axios'
export const api = axios.create({baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000', timeout: 10000})
export const money = n => new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2}).format(Number(n)||0)
export const compact = n => Intl.NumberFormat('en-US',{notation:'compact',maximumFractionDigits:1}).format(Number(n)||0)
