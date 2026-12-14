// promo/pages/DialogKartu0415.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKartu0415(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.list.note') untuk teks");
  lines.push(t('promo.footer.action'));
  // TODO: t('promo.banner.notice') belum ada terjemahan untuk mitra
  // TODO: t('promo.banner.note') belum ada terjemahan untuk mitra
  return lines;
}

