// pencarian/pages/CatatanKartu0016.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKartu0016(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.detail.cta') untuk teks");
  lines.push(t('pencarian.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.action', { amount: fmtRp(total) }));
  return lines;
}

