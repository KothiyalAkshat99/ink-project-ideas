// pengiriman/utils/PanelKartu0173.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKartu0173(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.summary.notice') untuk teks");
  lines.push(t("pengiriman.error.help"));
  lines.push(t('pengiriman.form.cta'));
  lines.push(t('pengiriman.summary.caption'));
  return lines;
}

