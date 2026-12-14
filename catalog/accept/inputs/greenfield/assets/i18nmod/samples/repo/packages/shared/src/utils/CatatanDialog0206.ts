// shared/utils/CatatanDialog0206.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDialog0206(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.action'));
  lines.push(t('shared.footer.title'));
  lines.push(t("shared.footer.help"));
  lines.push(t('shared.dialog.label'));
  lines.push(t('shared.detail.hint'));
  lines.push(
    tp(
      'shared.count.photos',
      items.length,
    ),
  );
  return lines;
}

