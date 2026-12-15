// shared/pages/BannerDetail0160.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDetail0160(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.form.note') untuk teks");
  lines.push(t('shared.form.action', { amount: fmtRp(total) }));
  lines.push(t("shared.empty.action"));
  return lines;
}

