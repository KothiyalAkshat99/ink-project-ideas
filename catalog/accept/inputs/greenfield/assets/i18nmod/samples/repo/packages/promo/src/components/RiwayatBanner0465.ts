// promo/components/RiwayatBanner0465.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBanner0465(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("promo.list.cta", { amount: fmtRp(total) }));
  lines.push(t("promo.form.title"));
  lines.push("pakai t('promo.dialog.note') untuk teks");
  lines.push(t('promo.footer.hint'));
  lines.push(t("promo.list.action"));
  lines.push(t('promo.summary.help'));
  return lines;
}

