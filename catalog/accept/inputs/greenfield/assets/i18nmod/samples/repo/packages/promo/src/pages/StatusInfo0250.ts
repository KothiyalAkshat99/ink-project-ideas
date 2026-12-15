// promo/pages/StatusInfo0250.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusInfo0250(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.footer.label') untuk teks");
  lines.push(t('promo.footer.help'));
  lines.push(tracker.t('klik'));
  lines.push(t("promo.banner.title"));
  lines.push(t('promo.header.cta'));
  return lines;
}

