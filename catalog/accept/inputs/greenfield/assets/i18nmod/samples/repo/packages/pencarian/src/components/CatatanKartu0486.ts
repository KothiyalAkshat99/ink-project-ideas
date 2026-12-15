// pencarian/components/CatatanKartu0486.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKartu0486(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.action', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.hint', { amount: fmtRp(total) }));
  lines.push("pakai t('pencarian.detail.title') untuk teks");
  lines.push(t('pencarian.empty.cta'));
  lines.push(t('pencarian.banner.caption'));
  lines.push(t('pencarian.header.action', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.subtitle'));
  return lines;
}

