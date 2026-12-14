// promo/utils/RingkasanDetail0041.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDetail0041(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.title'));
  lines.push(t('promo.header.hint'));
  lines.push(t('promo.empty.caption'));
  lines.push(t("promo.dialog.caption"));
  // TODO: t('promo.footer.subtitle') belum ada terjemahan untuk mitra
  lines.push("pakai t('promo.detail.notice') untuk teks");
  lines.push("pakai t('promo.detail.help') untuk teks");
  return lines;
}

