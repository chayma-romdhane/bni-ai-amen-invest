/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ['class'],
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        // Charte BNI-AI — couleurs estimées à partir du site ameninvest.com et du logo (non officielles).
        // Les noms historiques sont conservés pour que toute l'application adopte la palette.
        amen: {
          navy: '#012958', // principal
          deep: '#011B3B',
          blue: '#1E3B89', // secondaire (logo)
          'blue-50': '#E6EBF5',
          green: '#15771F', // actions principales
          'green-hover': '#126A1B',
          'green-light': '#229538', // accent non textuel uniquement
          'green-50': '#E7F1E8',
          bg: '#F6F4EF', // fond « papier »
          surface: '#FBFAF7',
          text: '#17212E',
          'text-2': '#4F5967',
          muted: '#646B75', // AA sur blanc et sur papier
          border: '#E4DFD5',
          'border-soft': '#EEEAE2',
          warn: '#9A6417', // AA en texte
          'warn-50': '#F7EEDC',
          danger: '#B42318',
          'danger-50': '#FBE9E7',
        },
        border: 'hsl(var(--border))',
        input: 'hsl(var(--input))',
        ring: 'hsl(var(--ring))',
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        primary: {
          DEFAULT: 'hsl(var(--primary))',
          foreground: 'hsl(var(--primary-foreground))',
        },
        secondary: {
          DEFAULT: 'hsl(var(--secondary))',
          foreground: 'hsl(var(--secondary-foreground))',
        },
        destructive: {
          DEFAULT: 'hsl(var(--destructive))',
          foreground: 'hsl(var(--destructive-foreground))',
        },
        muted: {
          DEFAULT: 'hsl(var(--muted))',
          foreground: 'hsl(var(--muted-foreground))',
        },
        accent: {
          DEFAULT: 'hsl(var(--accent))',
          foreground: 'hsl(var(--accent-foreground))',
        },
        popover: {
          DEFAULT: 'hsl(var(--popover))',
          foreground: 'hsl(var(--popover-foreground))',
        },
        card: {
          DEFAULT: 'hsl(var(--card))',
          foreground: 'hsl(var(--card-foreground))',
        },
      },
      fontFamily: {
        sans: ['"IBM Plex Sans"', 'system-ui', '-apple-system', '"Segoe UI"', 'sans-serif'],
        serif: ['"Source Serif 4"', 'Georgia', '"Times New Roman"', 'serif'],
        display: ['"Source Serif 4"', 'Georgia', '"Times New Roman"', 'serif'],
        arabic: ['"IBM Plex Sans Arabic"', '"IBM Plex Sans"', '"Segoe UI"', 'Tahoma', 'sans-serif'],
      },
      fontSize: {
        overline: ['0.75rem', { lineHeight: '1.2', letterSpacing: '0.08em' }],
        caption: ['0.78125rem', { lineHeight: '1.4' }],
        ui: ['0.84375rem', { lineHeight: '1.45' }],
        body: ['0.875rem', { lineHeight: '1.5' }],
      },
      spacing: {
        section: '2rem',
      },
      borderRadius: {
        xl: '12px',
        lg: 'var(--radius)',
        md: 'calc(var(--radius) - 2px)',
        sm: 'calc(var(--radius) - 4px)',
      },
      boxShadow: {
        soft: 'none',
        card: '0 10px 28px -16px rgba(1, 41, 88, 0.28)',
        // Élévation des panneaux : à peine perceptible, donne de la profondeur sans effet « carte flottante »
        panel: '0 1px 2px rgba(1, 41, 88, 0.04), 0 4px 14px -8px rgba(1, 41, 88, 0.10)',
        hero: '0 18px 40px -24px rgba(1, 27, 59, 0.55)',
      },
      keyframes: {
        'fade-in': {
          from: { opacity: '0', transform: 'translateY(6px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        'slide-in-right': {
          from: { opacity: '0', transform: 'translateX(12px)' },
          to: { opacity: '1', transform: 'translateX(0)' },
        },
        'pulse-soft': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.6' },
        },
        // Apparition des blocs d'une page (une seule fois, décalée)
        rise: {
          from: { opacity: '0', transform: 'translateY(10px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        // Ouverture des menus et panneaux
        pop: {
          from: { opacity: '0', transform: 'translateY(-4px) scale(0.98)' },
          to: { opacity: '1', transform: 'translateY(0) scale(1)' },
        },
        // Points de « réflexion » de l'assistant
        dot: {
          '0%, 80%, 100%': { opacity: '0.25', transform: 'translateY(0)' },
          '40%': { opacity: '1', transform: 'translateY(-2px)' },
        },
        // Pastille « nouveau » : un seul halo discret
        halo: {
          '0%': { boxShadow: '0 0 0 0 rgba(34,149,56,0.45)' },
          '100%': { boxShadow: '0 0 0 6px rgba(34,149,56,0)' },
        },
      },
      animation: {
        rise: 'rise 480ms cubic-bezier(0.2, 0.7, 0.2, 1) both',
        pop: 'pop 140ms ease-out both',
        dot: 'dot 1.1s ease-in-out infinite',
        halo: 'halo 1.6s ease-out 2',
        'fade-in': 'fade-in 0.35s ease-out',
        'slide-in-right': 'slide-in-right 0.3s ease-out',
        'pulse-soft': 'pulse-soft 1.5s ease-in-out infinite',
      },
    },
  },
  plugins: [],
}
