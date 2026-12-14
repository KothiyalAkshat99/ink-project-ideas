// promo/pages/FormulirFilter0343.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFilter0343(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.header.note'));
  lines.push("pakai t('promo.list.label') untuk teks");
  lines.push(t('promo.banner.hint'));
  // TODO: t('promo.list.notice') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

