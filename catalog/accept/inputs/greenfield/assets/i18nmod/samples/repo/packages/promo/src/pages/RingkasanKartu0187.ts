// promo/pages/RingkasanKartu0187.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKartu0187(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.label'));
  lines.push(t('promo.form.label'));
  lines.push("pakai t('promo.header.title') untuk teks");
  lines.push(t('promo.footer.action'));
  lines.push(t('promo.list.title'));
  lines.push(t("promo.header.subtitle", { amount: fmtRp(total) }));
  // TODO: t('promo.footer.help') belum ada terjemahan untuk mitra
  return lines;
}

