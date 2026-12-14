// pengiriman/components/PilihanRiwayat0036.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRiwayat0036(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.title'));
  lines.push("pakai t('pengiriman.banner.notice') untuk teks");
  lines.push(t ('pengiriman.error.hint'));
  return lines;
}

