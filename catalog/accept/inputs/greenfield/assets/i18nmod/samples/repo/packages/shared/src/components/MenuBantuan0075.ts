// shared/components/MenuBantuan0075.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuBantuan0075(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('shared.list.help') belum ada terjemahan untuk mitra
  lines.push(t('shared.footer.subtitle'));
  lines.push(t('shared.banner.action', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'shared.count.stores',
      items.length,
    ),
  );
  lines.push(t('shared.header.title', { amount: fmtRp(total) }));
  return lines;
}

