<svg class="{{ $class ?? 'icon' }}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
@switch($name)
    @case('dashboard')<rect x="3" y="3" width="8" height="8" rx="1.5"/><rect x="13" y="3" width="8" height="5" rx="1.5"/><rect x="13" y="10" width="8" height="11" rx="1.5"/><rect x="3" y="13" width="8" height="8" rx="1.5"/>@break
    @case('clientes')<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2"/><circle cx="18" cy="8" r="2"/><path d="M18 14a4 4 0 0 1 3 4v2"/>@break
    @case('veiculos')<path d="m5 11 1.5-5h11L19 11"/><rect x="3" y="11" width="18" height="7" rx="2"/><path d="M7 18v2m10-2v2M7 14h.01M17 14h.01"/>@break
    @case('locacoes')<rect x="4" y="5" width="16" height="16" rx="2"/><path d="M8 3v4m8-4v4M4 10h16m-11 5h6"/>@break
    @case('agencias')<path d="M3 21h18M5 21V7l7-4 7 4v14M9 10h.01M15 10h.01M9 14h.01M15 14h.01M10 21v-4h4v4"/>@break
    @case('frotas')<path d="M3 17h18M5 17l1-6h12l1 6M7 11l1-4h8l1 4M7 20h.01M17 20h.01"/>@break
    @case('adicionais')<circle cx="12" cy="12" r="9"/><path d="M12 8v8m-4-4h8"/>@break
    @case('multas')<path d="M12 3 2 20h20L12 3Z"/><path d="M12 9v5m0 3h.01"/>@break
    @case('manutencoes')<path d="M14.5 6.5a5 5 0 0 0-6.8 6.8L3 18l3 3 4.7-4.7a5 5 0 0 0 6.8-6.8L14 13l-3-3 3.5-3.5Z"/>@break
    @case('status')<circle cx="12" cy="12" r="9"/><path d="m8 12 2.5 2.5L16 9"/>@break
    @case('search')<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>@break
    @case('arrow')<path d="M5 12h14m-6-6 6 6-6 6"/>@break
    @case('chevron')<path d="m9 18 6-6-6-6"/>@break
    @case('plus')<path d="M12 5v14M5 12h14"/>@break
    @case('close')<path d="M6 6l12 12M18 6 6 18"/>@break
    @case('clock')<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>@break
    @case('money')<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="12" cy="12" r="3"/><path d="M6 12h.01M18 12h.01"/>@break
    @case('filter')<path d="M4 5h16M7 12h10m-7 7h4"/>@break
    @default<circle cx="12" cy="12" r="9"/>
@endswitch
</svg>
