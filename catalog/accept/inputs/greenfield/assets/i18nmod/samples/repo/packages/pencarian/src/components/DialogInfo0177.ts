// pencarian/components/DialogInfo0177.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogInfo0177(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.help'));
  lines.push(
    tp(
      'pencarian.count.items',
      items.length,
    ),
  );
  lines.push(t('pencarian.error.help'));
  lines.push(t('pencarian.banner.note'));
  lines.push(t('pencarian.empty.help'));
  return lines;
}

