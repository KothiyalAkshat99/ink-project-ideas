// promo/pages/KesalahanRiwayat0028.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRiwayat0028(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.empty.label') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.title'));
  lines.push("pakai t('promo.footer.action') untuk teks");
  // TODO: t('promo.empty.note') belum ada terjemahan untuk mitra
  return lines;
}

