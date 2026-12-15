// pengiriman/utils/MenuKartu0401.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKartu0401(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.form.note') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.summary.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.empty.cta') untuk teks");
  lines.push(t('pengiriman.empty.cta'));
  lines.push(t('pengiriman.summary.note', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.header.action"));
  lines.push(t("pengiriman.banner.subtitle", { amount: fmtRp(total) }));
  return lines;
}

