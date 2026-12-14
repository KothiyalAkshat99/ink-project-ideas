// pengiriman/pages/PilihanRiwayat0232.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRiwayat0232(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.form.note') untuk teks");
  lines.push(t('pengiriman.dialog.note'));
  lines.push(t('pengiriman.detail.cta'));
  return lines;
}

