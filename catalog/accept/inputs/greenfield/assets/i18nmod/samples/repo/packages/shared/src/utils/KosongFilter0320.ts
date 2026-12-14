// shared/utils/KosongFilter0320.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFilter0320(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.error.cta'));
  lines.push(t('shared.footer.subtitle'));
  lines.push(t('shared.banner.cta'));
  lines.push(t("shared.header.notice"));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.list.help'));
  return lines;
}

