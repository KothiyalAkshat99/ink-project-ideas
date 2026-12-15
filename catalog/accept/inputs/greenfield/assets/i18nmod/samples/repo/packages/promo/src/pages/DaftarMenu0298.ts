// promo/pages/DaftarMenu0298.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarMenu0298(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.list.notice') untuk teks");
  lines.push("pakai t('promo.header.help') untuk teks");
  lines.push(t ('promo.empty.notice'));
  // TODO: t('promo.dialog.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

