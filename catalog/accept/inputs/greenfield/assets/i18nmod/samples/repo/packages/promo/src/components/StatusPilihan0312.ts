// promo/components/StatusPilihan0312.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPilihan0312(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('promo.dialog.note'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('promo.footer.action') untuk teks");
  lines.push(t("promo.dialog.caption"));
  lines.push(t ('promo.error.hint'));
  lines.push(t('promo.empty.help'));
  lines.push(tracker.t('klik'));
  return lines;
}

